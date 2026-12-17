import 'dart:io';
import 'dart:math' as math;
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
    final bytes = await baked.toByteData(format: ui.ImageByteFormat.png);
    if (bytes == null) {
      throw StateError('Could not encode the edited photo.');
    }

    final directory = await getTemporaryDirectory();
    final file = File(
      '${directory.path}/lighting_${DateTime.now().millisecondsSinceEpoch}.png',
    );
    await file.writeAsBytes(bytes.buffer.asUint8List());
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

  void _paintSpotlight(Canvas canvas, Size size, LightingSettings settings) {
    final center = Offset(
      settings.center.dx * size.width,
      settings.center.dy * size.height,
    );
    final radius = settings.radius * math.max(size.width, size.height);
    final midStop = (1 - settings.softness).clamp(0.08, 0.9);
    final rect = Offset.zero & size;

    if (settings.warmth.abs() > 0.005) {
      final warmColor = settings.warmth >= 0
          ? const Color(0xFFFFA726)
          : const Color(0xFF42A5F5);
      final tintPaint = Paint()
        ..blendMode = BlendMode.softLight
        ..color = warmColor.withValues(alpha: (settings.warmth.abs() * 0.28).clamp(0.0, 0.35));
      canvas.drawRect(rect, tintPaint);
    }

    if (settings.ambientDim > 0.005) {
      final dimAlpha = settings.ambientDim.clamp(0.0, 0.85);
      final dimPaint = Paint()
        ..blendMode = BlendMode.srcOver
        ..shader = RadialGradient(
          colors: [
            Colors.transparent,
            Colors.black.withValues(alpha: dimAlpha * 0.52),
            Colors.black.withValues(alpha: dimAlpha),
          ],
          stops: [0, midStop, 1],
        ).createShader(Rect.fromCircle(center: center, radius: radius));
      canvas.drawRect(rect, dimPaint);
    }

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
    canvas.drawRect(rect, paint);

    if (settings.contrast.abs() > 0.005) {
      final alpha = (settings.contrast.abs() * 0.22).clamp(0.0, 0.16);
      final contrastPaint = Paint()
        ..blendMode = settings.contrast >= 0 ? BlendMode.overlay : BlendMode.softLight
        ..color = (settings.contrast >= 0 ? Colors.black : Colors.white)
            .withValues(alpha: alpha);
      canvas.drawRect(rect, contrastPaint);
    }

    if (settings.vignette > 0.005) {
      final vignetteAlpha = settings.vignette.clamp(0.0, 0.85);
      final frameCenter = rect.center;
      final frameRadius = math.sqrt(
        size.width * size.width + size.height * size.height,
      ) / 2.0;
      final vignettePaint = Paint()
        ..blendMode = BlendMode.srcOver
        ..shader = RadialGradient(
          colors: [
            Colors.transparent,
            Colors.black.withValues(alpha: vignetteAlpha * 0.35),
            Colors.black.withValues(alpha: vignetteAlpha),
          ],
          stops: const [0.35, 0.72, 1.0],
        ).createShader(Rect.fromCircle(center: frameCenter, radius: frameRadius));
      canvas.drawRect(rect, vignettePaint);
    }
  }
}
