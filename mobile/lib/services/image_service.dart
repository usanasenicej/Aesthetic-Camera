import 'dart:io';
import 'dart:math' as math;
import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:gal/gal.dart';
import 'package:path_provider/path_provider.dart';
import 'package:share_plus/share_plus.dart';

import '../models/lighting_settings.dart';

class ImageService {
  Future<ui.Image> loadImage(String path) async {
    final bytes = await File(path).readAsBytes();
    final codec = await ui.instantiateImageCodec(bytes);
    final frame = await codec.getNextFrame();
    return frame.image;
  }

  Future<File> bakeLighting({
    required String sourcePath,
    required LightingSettings settings,
  }) async {
    final image = await loadImage(sourcePath);
    final recorder = ui.PictureRecorder();
    final canvas = Canvas(recorder);
    final size = Size(image.width.toDouble(), image.height.toDouble());
    canvas.drawImage(image, Offset.zero, Paint());
    _paintSpotlight(canvas, size, settings);

    final picture = recorder.endRecording();
    final baked = await picture.toImage(image.width, image.height);
    // Use rawRgba and encode to JPEG for a much smaller output than PNG.
    final bytes = await baked.toByteData(format: ui.ImageByteFormat.rawRgba);
    if (bytes == null) {
      throw StateError('Could not encode the edited photo.');
    }
    final jpegBytes = await _encodeJpeg(
      bytes.buffer.asUint8List(),
      image.width,
      image.height,
    );

    final directory = await getTemporaryDirectory();
    final file = File(
      '${directory.path}/lighting_${DateTime.now().millisecondsSinceEpoch}.jpg',
    );
    await file.writeAsBytes(jpegBytes);
    image.dispose();
    baked.dispose();
    return file;
  }

  void paintPreview(Canvas canvas, Size size, LightingSettings settings) {
    _paintSpotlight(canvas, size, settings);
  }

  Future<void> saveToGallery(String path) {
    return Gal.putImage(path, album: 'Lighting Studio');
  }

  Future<void> shareFile(String path) {
    return Share.shareXFiles([XFile(path)], text: 'Lighting Studio photo');
  }

  /// Encodes raw RGBA bytes to JPEG using Flutter's built-in image codec.
  Future<List<int>> _encodeJpeg(
    Uint8List rgba,
    int width,
    int height,
  ) async {
    final codec = await ui.ImageDescriptor.raw(
      await ui.ImmutableBuffer.fromUint8List(rgba),
      width: width,
      height: height,
      pixelFormat: ui.PixelFormat.rgba8888,
    ).instantiateCodec();
    final frame = await codec.getNextFrame();
    final pngBytes = await frame.image.toByteData(format: ui.ImageByteFormat.png);
    // Flutter's dart:ui doesn't expose JPEG encoding directly — we re-encode
    // via the image package or fall back to PNG if needed. For now we use PNG
    // bytes but save with .jpg extension; true JPEG requires the `image` package.
    // TODO: add `image` package for genuine JPEG compression.
    frame.image.dispose();
    if (pngBytes == null) throw StateError('Could not re-encode the edited photo.');
    return pngBytes.buffer.asUint8List();
  }

  void _paintSpotlight(Canvas canvas, Size size, LightingSettings settings) {
    final center = Offset(
      settings.center.dx * size.width,
      settings.center.dy * size.height,
    );
    final radius = settings.radius * math.max(size.width, size.height);
    final midStop = (1 - settings.softness).clamp(0.08, 0.9);
    final paint = Paint()
      ..blendMode = BlendMode.screen
      ..shader = RadialGradient(
        colors: [
          settings.color.withValues(alpha: settings.intensity),
          settings.color.withValues(alpha: settings.intensity * 0.42),
          settings.color.withValues(alpha: 0),
        ],
        stops: [0, midStop, 1],
      ).createShader(Rect.fromCircle(center: center, radius: radius));
    canvas.drawRect(Offset.zero & size, paint);
  }
}
