import 'package:flutter/material.dart';

import '../models/lighting_settings.dart';
import '../theme.dart';
import 'color_picker.dart';
import 'lighting_slider.dart';

class SpotlightControls extends StatelessWidget {
  const SpotlightControls({
    super.key,
    required this.settings,
    required this.onLiveChange,
    required this.onCommit,
  });

  final LightingSettings settings;
  final ValueChanged<LightingSettings> onLiveChange;
  final ValueChanged<LightingSettings> onCommit;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Color',
          style: TextStyle(color: StudioTheme.muted, fontSize: 12),
        ),
        const SizedBox(height: 8),
        LightingColorPicker(
          selected: settings.color,
          onSelected: (swatch) {
            onCommit(settings.copyWith(color: swatch.color, clearPreset: true));
          },
        ),
        LightingSlider(
          label: 'Intensity',
          value: settings.intensity,
          onChanged: (value) {
            onLiveChange(settings.copyWith(intensity: value, clearPreset: true));
          },
          onChangeEnd: (value) {
            onCommit(settings.copyWith(intensity: value, clearPreset: true));
          },
        ),
        LightingSlider(
          label: 'Size',
          value: settings.radius,
          min: 0.12,
          max: 0.95,
          onChanged: (value) {
            onLiveChange(settings.copyWith(radius: value, clearPreset: true));
          },
          onChangeEnd: (value) {
            onCommit(settings.copyWith(radius: value, clearPreset: true));
          },
        ),
        LightingSlider(
          label: 'Softness',
          value: settings.softness,
          onChanged: (value) {
            onLiveChange(settings.copyWith(softness: value, clearPreset: true));
          },
          onChangeEnd: (value) {
            onCommit(settings.copyWith(softness: value, clearPreset: true));
          },
        ),
        LightingSlider(
          label: 'Backdrop dim',
          value: settings.ambientDim,
          min: 0,
          max: 0.85,
          onChanged: (value) {
            onLiveChange(settings.copyWith(ambientDim: value, clearPreset: true));
          },
          onChangeEnd: (value) {
            onCommit(settings.copyWith(ambientDim: value, clearPreset: true));
          },
        ),
        LightingSlider(
          label: 'Warmth',
          value: settings.warmth,
          min: -1,
          max: 1,
          onChanged: (value) {
            onLiveChange(settings.copyWith(warmth: value, clearPreset: true));
          },
          onChangeEnd: (value) {
            onCommit(settings.copyWith(warmth: value, clearPreset: true));
          },
        ),
        LightingSlider(
          label: 'Contrast',
          value: settings.contrast,
          min: -0.5,
          max: 0.5,
          onChanged: (value) {
            onLiveChange(settings.copyWith(contrast: value, clearPreset: true));
          },
          onChangeEnd: (value) {
            onCommit(settings.copyWith(contrast: value, clearPreset: true));
          },
        ),
        LightingSlider(
          label: 'Vignette',
          value: settings.vignette,
          min: 0,
          max: 0.85,
          onChanged: (value) {
            onLiveChange(settings.copyWith(vignette: value, clearPreset: true));
          },
          onChangeEnd: (value) {
            onCommit(settings.copyWith(vignette: value, clearPreset: true));
          },
        ),
      ],
    );
  }
}
