import 'package:flutter/material.dart';

import '../models/lighting_settings.dart';
import '../services/image_service.dart';

class SpotlightOverlay extends StatelessWidget {
  const SpotlightOverlay({super.key, required this.settings});

  final LightingSettings settings;

  @override
  Widget build(BuildContext context) {
    return IgnorePointer(
      child: CustomPaint(
        painter: _SpotlightPainter(settings),
        child: const SizedBox.expand(),
      ),
    );
  }
}

// Shared stateless image service — ImageService has no mutable state so a
// single static instance avoids allocating one on every repaint frame.
final _sharedImages = ImageService();

class _SpotlightPainter extends CustomPainter {
  _SpotlightPainter(this.settings);

  final LightingSettings settings;

  @override
  void paint(Canvas canvas, Size size) {
    _sharedImages.paintPreview(canvas, size, settings);
  }

  @override
  bool shouldRepaint(covariant _SpotlightPainter oldDelegate) {
    return oldDelegate.settings != settings;
  }
}
