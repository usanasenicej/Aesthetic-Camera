
# Smartphone Virtual Lighting Studio 📸

**A mobile photography lighting application built with Flutter and Python.**

---

## Overview

Smartphone Virtual Lighting Studio is a mobile application designed to make creative photography lighting more accessible and affordable.

The project combines smartphone hardware capabilities with digital image-processing techniques to give users greater control over how their photographs are illuminated and edited.

It explores two complementary approaches to lighting:

- **Physical Lighting:** Uses the smartphone's built-in flashlight as a portable light source, with brightness adjustments on supported devices.
- **Digital Lighting:** Applies customizable lighting effects to photographs, including adjustable spotlights, colors, intensity, position, and softness.

By combining physical illumination with digital enhancement, the application aims to recreate studio-inspired lighting effects without requiring dedicated photography equipment.

## The Problem

Professional photography lighting equipment, including ring lights, softboxes, reflectors, and RGB lights, can be expensive and inconvenient to carry.

Although smartphones already have cameras and built-in flashlights, their native features offer limited control over creative lighting.

Smartphone Virtual Lighting Studio explores how existing smartphone hardware and software-based image processing can be used to provide more accessible photography lighting tools.

## Features

### 1. Physical Lighting

- Control the smartphone's built-in flashlight.
- Turn the torch on and off.
- Adjust flashlight intensity on supported devices.
- Use the smartphone as a portable light source during photography.

### 2. Digital Lighting

- Add circular spotlight effects to photographs.
- Adjust spotlight position and size.
- Control lighting intensity.
- Adjust edge softness for smoother lighting transitions.
- Apply different lighting colors.

### 3. Color Customization

Available lighting colors include:

- White
- Warm
- Orange
- Red
- Blue
- Purple
- Pink
- Green

### 4. Photo Editing

- Import photographs from device storage.
- Preview lighting modifications.
- Customize lighting effects.
- Undo and redo editing changes.
- Reset adjustments.
- Export edited photographs while preserving the original image.

### 5. Lighting Presets

The proposed preset collection includes:

- **Warm Portrait:** Warm-toned lighting for portrait photography.
- **Blue Studio:** Cool blue lighting for creative photography.
- **Product Spotlight:** Focused illumination for product photography.

## Technology Stack

| Technology | Purpose |
|---|---|
| Flutter | Mobile application interface |
| Dart | Application development and logic |
| Python | Supporting image-processing operations |
| Android APIs | Smartphone hardware integration |
| Git & GitHub | Version control and project management |

## System Architecture

The application follows a mobile-first architecture, with Flutter handling the user interface and smartphone interactions while Python supports image-processing functionality.

The main components include:

1. **Presentation Layer:** Flutter screens, controls, and user interactions.
2. **Hardware Integration Layer:** Smartphone camera and flashlight functionality.
3. **Processing Layer:** Image manipulation, spotlight generation, color adjustment, and blending.
4. **Image Management Layer:** Photograph importing, editing history, previewing, and exporting.

### Application Workflow

```text
                 USER
                   |
                   v
          FLUTTER APPLICATION
                   |
          +--------+--------+
          |                 |
          v                 v
        CAMERA          FLASHLIGHT
          |                 |
          v                 v
     PHOTO CAPTURE     PHYSICAL LIGHT
          |
          v
    IMAGE PROCESSING
        (PYTHON)
          |
          v
     DIGITAL LIGHTING
          |
          v
      PHOTO PREVIEW
          |
          v
      EXPORT / SHARE
```

## Project Structure

The following structure represents the proposed organization of the project:

```text
smartphone-virtual-lighting-studio/
│
├── frontend/
│   ├── lib/
│   │   ├── main.dart
│   │   ├── screens/
│   │   │   ├── home_screen.dart
│   │   │   ├── camera_screen.dart
│   │   │   ├── lighting_screen.dart
│   │   │   └── editor_screen.dart
│   │   ├── widgets/
│   │   │   ├── spotlight_controls.dart
│   │   │   ├── color_picker.dart
│   │   │   └── lighting_slider.dart
│   │   ├── services/
│   │   │   ├── camera_service.dart
│   │   │   ├── flashlight_service.dart
│   │   │   └── image_service.dart
│   │   ├── models/
│   │   │   └── lighting_settings.dart
│   │   └── utils/
│   ├── assets/
│   ├── test/
│   └── pubspec.yaml
│
├── backend/
│   ├── main.py
│   ├── image_processing/
│   │   ├── __init__.py
│   │   ├── spotlight.py
│   │   ├── color_adjustment.py
│   │   └── image_blending.py
│   ├── services/
│   │   └── lighting_service.py
│   ├── utils/
│   └── requirements.txt
│
├── docs/
│   └── project_overview.pdf
│
├── .gitignore
├── LICENSE
└── README.md
```

*Note: This is a suggested structure. Actual filenames and directories should reflect the implementation.*

## Getting Started

### Prerequisites

Before running the project, ensure you have:

- Flutter SDK installed.
- Dart SDK.
- Python 3 installed.
- Android Studio or another compatible development environment.
- Git.
- An Android smartphone or emulator.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/smartphone-virtual-lighting-studio.git

cd smartphone-virtual-lighting-studio
```

### 2. Set Up the Flutter Application

```bash
cd frontend

flutter pub get

flutter run
```

### 3. Set Up the Python Environment

Open another terminal from the project root:

```bash
cd backend

python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

If the backend uses FastAPI, start the server with:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

*Note: Adjust the startup command according to the actual backend framework and entry point.*

## How It Works

The intended user workflow consists of six stages:

1. **Launch:** Open the application and select Physical Lighting or Digital Lighting.
2. **Configure:** Choose the available lighting settings.
3. **Illuminate:** Activate the smartphone flashlight when physical lighting is required.
4. **Capture:** Take a photograph or import an existing image.
5. **Customize:** Adjust lighting color, position, size, intensity, and softness.
6. **Export:** Save or share the edited photograph.

## Technical Considerations

The application operates within the hardware and software limitations of smartphones.

- Flashlight brightness adjustment depends on device compatibility.
- Software cannot physically transform a standard white LED into an RGB light source.
- Digital lighting effects modify photograph pixels rather than changing the physical light emitted by the device.
- Physical illumination quality varies across smartphone models.
- Digital lighting simulations may not perfectly reproduce real-world reflections and shadows.
- High-resolution image processing requires efficient memory management.

## Performance and Scalability

The architecture prioritizes on-device operations wherever practical to reduce network dependencies and infrastructure costs.

Performance considerations include:

- Efficient image-processing algorithms.
- Responsive editing controls.
- Reduced memory consumption.
- Reliable image exports.
- Compatibility testing across different Android devices.

Future cloud-based functionality could support optional synchronization, analytics, backup, and remote configuration.

## Future Development

Potential improvements include:

<<<<<<< HEAD
- AI-assisted subject detection and background segmentation.
- More realistic lighting simulation and blending.
- Additional customizable lighting presets.
- Improved compatibility across Android devices.
- Real-time video lighting effects.
- Cloud backup and synchronization.
- Multi-device synchronized lighting.
- iOS support.
=======
4\. \*\*Capture:\*\* Take a photograph using the camera.

5\. \*\*Customize:\*\* Adjust the spotlight's color, position, size, intensity and softness.

6\. \*\*Export:\*\* Save or share the enhanced photograph.



\## 9. Technical Considerations



The application works within the limitations of smartphone hardware.



\- Flashlight brightness adjustment depends on device support.

\- A software application cannot physically transform a standard white LED into an RGB light.

\- Digital color effects modify the photograph rather than changing the physical light emitted by the phone.

\- The quality of physical illumination varies across smartphone models.

\- Digital lighting effects may not perfectly reproduce real-world reflections and shadows.



These limitations make device compatibility and realistic image processing important considerations.



\## 10. Future Improvements



Potential future development directions include:



\- AI-powered subject detection and background separation.

\- More realistic lighting and blending algorithms.

\- Additional customizable lighting presets.

\- Improved compatibility across Android devices.

\- Video lighting and real-time effects.

\- Cloud backup and synchronization.

\- Multi-phone synchronized lighting.

\- iOS support.



\## 11. Scalability and Performance



The proposed architecture prioritizes on-device camera operations and image processing to reduce unnecessary server costs and network dependencies.



Future cloud functionality could support analytics, crash reporting, remote configurations and optional synchronization.



Performance improvements should focus on:



\- Responsive editing controls.

\- Efficient image processing.

\- Reduced memory consumption.

\- Reliable photograph exports.

\- Testing across low-, mid- and high-range Android devices.



\## 12. Recent Studio Updates

\- **Additional Presets:** Added `Golden Hour` (`golden_hour`) and `Dramatic Rim` (`dramatic_rim`) alongside `Warm Portrait`, `Blue Studio`, and `Product Spotlight`.

\- **Contrast & Vignette Controls:** Added `contrast` (`-0.5` to `0.5`) and `vignette` (`0.0` to `0.85`) adjustments across both the Flutter editor and the Python processing pipeline.

\- **New Backend Endpoints:** Added `GET /lighting/presets/{preset_id}`, `GET /photos/{photo_id}`, and `GET /stats`.



\## 13. Contributing



Contributions, suggestions and improvements are welcome.
>>>>>>> 20a6feb (docs: document new presets, contrast/vignette controls, and API endpoints)

## Recent Studio Updates

- **Additional Presets:** Added `Golden Hour` (`golden_hour`) and `Dramatic Rim` (`dramatic_rim`) alongside `Warm Portrait`, `Blue Studio`, and `Product Spotlight`.
- **Contrast & Vignette Controls:** Added `contrast` (`-0.5` to `0.5`) and `vignette` (`0.0` to `0.85`) adjustments across both the Flutter editor and the Python processing pipeline.
- **New Backend Endpoints:** Added `GET /lighting/presets/{preset_id}`, `GET /photos/{photo_id}`, and `GET /stats`.

## Contributing

Contributions, suggestions, and improvements are welcome.

To contribute:

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test your implementation.
5. Submit a pull request describing your changes.

## License

This project is distributed under the MIT License. See the `LICENSE` file for details.

---

**Smartphone Virtual Lighting Studio**

*Making creative photography lighting more accessible, one smartphone at a time.* 📸
