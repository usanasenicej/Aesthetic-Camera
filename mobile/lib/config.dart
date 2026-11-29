import 'dart:io';

/// Backend API configuration.
///
/// HOW TO USE WITH A REAL PHONE (hotspot debugging):
///   1. Find your PC's IP on the phone's hotspot network:
///      - Windows: run `ipconfig` → look for the "Wireless LAN adapter" or hotspot adapter IP
///      - Typically something like 192.168.137.1 (Windows Mobile Hotspot default)
///   2. Run the app with:
///      flutter run --dart-define=API_BASE_URL=http://192.168.137.1:8000
///   OR hardcode [lanOverride] below for convenience during development.
///
/// The backend must also be reachable (firewall open on port 8000).
class ApiConfig {
  /// Hardcode your PC's LAN/hotspot IP here for quick local testing.
  /// Example: `static const String? lanOverride = 'http://192.168.137.1:8000';`
  /// Set back to null before committing to avoid leaking internal IPs.
  static const String? lanOverride = null;

  static String get baseUrl {
    // 1. Build-time override (most flexible — use for CI or device testing)
    const fromDefine = String.fromEnvironment('API_BASE_URL');
    if (fromDefine.isNotEmpty) {
      return fromDefine;
    }

    // 2. Developer convenience hardcode (see lanOverride above)
    if (lanOverride != null) {
      return lanOverride!;
    }

    // 3. Android emulator loopback alias
    if (Platform.isAndroid) {
      return 'http://10.0.2.2:8000';
    }

    // 4. iOS simulator / desktop fallback
    return 'http://127.0.0.1:8000';
  }
}
