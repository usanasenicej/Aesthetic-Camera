import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;

import '../config.dart';
import '../models/lighting_settings.dart';

class PhotoApi {
  Future<bool> checkHealth() async {
    try {
      final response = await http
          .get(Uri.parse('${ApiConfig.baseUrl}/health'))
          .timeout(const Duration(seconds: 4));
      return response.statusCode >= 200 && response.statusCode < 300;
    } catch (_) {
      return false;
    }
  }

  Future<Map<String, dynamic>> fetchStats() async {
    final response = await http
        .get(Uri.parse('${ApiConfig.baseUrl}/stats'))
        .timeout(const Duration(seconds: 6));
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw HttpException('Could not load studio stats (${response.statusCode})');
    }
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<List<Map<String, dynamic>>> listPhotos() async {
    final response = await http
        .get(Uri.parse('${ApiConfig.baseUrl}/photos'))
        .timeout(const Duration(seconds: 10));
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw HttpException('Could not load photos (${response.statusCode})');
    }
    final decoded = jsonDecode(response.body) as List<dynamic>;
    return decoded.cast<Map<String, dynamic>>();
  }

  Future<void> deletePhoto(int id) async {
    final response = await http
        .delete(Uri.parse('${ApiConfig.baseUrl}/photos/$id'))
        .timeout(const Duration(seconds: 10));
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw HttpException('Delete failed (${response.statusCode})');
    }
  }

  Future<void> upload(File photo) async {
    final request = http.MultipartRequest(
      'POST',
      Uri.parse('${ApiConfig.baseUrl}/photos'),
    );
    request.files.add(await http.MultipartFile.fromPath('file', photo.path));

    final response = await request.send().timeout(const Duration(seconds: 20));
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw HttpException('Upload failed (${response.statusCode})');
    }
  }

  Future<File> processOnServer({
    required File photo,
    required LightingSettings settings,
    required String outputPath,
  }) async {
    final request = http.MultipartRequest(
      'POST',
      Uri.parse('${ApiConfig.baseUrl}/lighting/process'),
    );
    request.files.add(await http.MultipartFile.fromPath('file', photo.path));
    request.fields.addAll({
      'center_x': settings.center.dx.toString(),
      'center_y': settings.center.dy.toString(),
      'radius': settings.radius.toString(),
      'intensity': settings.intensity.toString(),
      'softness': settings.softness.toString(),
      'ambient_dim': settings.ambientDim.toString(),
      'warmth': settings.warmth.toString(),
      'contrast': settings.contrast.toString(),
      'vignette': settings.vignette.toString(),
      'color_r': _byte(settings.color.r).toString(),
      'color_g': _byte(settings.color.g).toString(),
      'color_b': _byte(settings.color.b).toString(),
    });

    final streamed = await request.send().timeout(const Duration(seconds: 45));
    if (streamed.statusCode < 200 || streamed.statusCode >= 300) {
      throw HttpException('Processing failed (${streamed.statusCode})');
    }
    final bytes = await streamed.stream.toBytes();
    final file = File(outputPath);
    await file.writeAsBytes(bytes);
    return file;
  }
}

int _byte(double channel) => (channel * 255.0).round().clamp(0, 255);
