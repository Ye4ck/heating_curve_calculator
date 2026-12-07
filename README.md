# Heating Curve Calculator for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/custom-components/hacs)
[![GitHub release](https://img.shields.io/github/release/Ye4ck/heating_curve_calculator.svg)](https://github.com/Ye4ck/heating_curve_calculator/releases)

[English](#english) | [Deutsch](#deutsch)

---

## English

A Home Assistant custom integration for calculating optimal flow temperature based on outdoor temperature using a heating curve with hysteresis.

### Features

- 🌡️ **Dynamic Flow Temperature Calculation** - Automatically calculates optimal flow temperature based on outdoor conditions
- 📊 **Two Calculation Modes**:
  - Classic mode (based on target room temperature)
  - Exponent mode (EN 442 radiator curve)
- 🔁 **Room Temperature Feedback** - Optional switch that corrects the flow temperature using the actual room temperature, in any mode
- 🎚️ **Fully Adjustable Parameters** - All parameters can be adjusted via Number and Select entities
- 🔄 **Hysteresis Support** - Prevents frequent temperature changes and reduces wear on heating system
- 🎛️ **Real-time Updates** - Changes take effect immediately without restarting
- 🌐 **Multi-language Support** - English and German translations included
- 📈 **Custom Lovelace Card** - Visualizes the heating curve as a graph with a style editor (colors, grid toggle)

### Installation

### HACS (Recommended)

1. Make sure [HACS](https://hacs.xyz/) is installed
2. Open HACS → ⋮ → Custom repositories
3. Add: `https://github.com/Ye4ck/heating_curve_calculator`
4. Category: **Integration**
5. Search for "Heating Curve Calculator" and install it
6. Restart Home Assistant
7. Add the integration via Settings → Devices & Services

#### Manual Installation

1. Copy the `custom_components/heating_curve` folder to your Home Assistant `custom_components` directory
2. Restart Home Assistant
3. Add the integration via Settings → Devices & Services → Add Integration → "Heating Curve Calculator"

### Configuration

#### Initial Setup

During setup, you only need to configure:

- **Name** - A friendly name for your heating curve
- **Outdoor Temperature Sensor** - Your outdoor temperature sensor (required)
- **Room Temperature Sensor** - Optional sensor for room temperature feedback

#### Adjustable Parameters (Number Entities)

All heating parameters can be adjusted anytime via the created Number entities:

| Entity | Description | Range | Default | Unit |
|--------|-------------|-------|---------|------|
| Curve Slope | Steepness of the heating curve | 0.1 - 5.0 | 1.4 | - |
| Curve Level | Parallel shift of the heating curve | -20.0 - 20.0 | 0.0 | °C |
| Target Room Temperature | Desired room temperature | 15.0 - 25.0 | 20.0 | °C |
| Min Flow Temperature | Minimum flow temperature | 15.0 - 50.0 | 20.0 | °C |
| Max Flow Temperature | Maximum flow temperature | 40.0 - 90.0 | 75.0 | °C |
| Hysteresis | Temperature change threshold | 0.0 - 5.0 | 1.0 | K |
| Room Influence | Weight of the room deviation (only with room sensor) | 0.1 - 5.0 | 1.0 | - |

#### Calculation Mode (Select Entity)

- **Classic** - Linear curve based on the target room temperature
- **Exponent** - Exponent (EN 442 radiator curve)

#### Room Temperature Feedback (Switch Entity)

- **Room Temperature Feedback** - When enabled, adds `room_influence × (T_room_target - T_room_actual)` to the flow temperature on top of whichever calculation mode is active. Requires a room sensor.

### How It Works

#### Heating Curve Formula

**Classic Mode:**
```
T_flow = T_room_target + slope × (T_room_target - T_outdoor) + level
```

**Exponent Mode:**
```
diff = max(T_room_target - T_outdoor, 0.0)
T_flow = T_room_target + slope × 20 × (diff / 20)^(1 / 1.3) + level
```

Applies a 1/1.3 (~0.77) radiator exponent to match real-world radiator heat output — trailing off sharply as outdoor temperature approaches room target temperature.

**Room Temperature Feedback (optional, in either mode):**
```
T_flow = T_flow + factor × (T_room_target - T_room_actual)
```

A room colder than the target raises the flow temperature, a room warmer than the target lowers it. `factor` is the **Room Influence** (default 1.0, dimensionless): with 1.0, every Kelvin of room deviation changes the flow temperature by 1 K. The Room Influence number entity and the Room Temperature Feedback switch only exist if a room sensor is configured.

The result is clamped between min and max flow temperature.

#### Hysteresis

Hysteresis prevents the flow temperature from changing too frequently:

- The calculated flow temperature only changes when the difference exceeds the hysteresis value
- Example with 1.0°C hysteresis:
  - Current: 45.0°C, Calculated: 45.5°C → **No change** (< 1.0°C difference)
  - Current: 45.0°C, Calculated: 46.2°C → **Change to 46.2°C** (≥ 1.0°C difference)

**Benefits:**
- Reduces heating system on/off cycles
- Extends equipment lifetime
- More stable heating behavior
- Lower energy consumption

**Recommended Settings:**
- Underfloor heating: 0.5-1.0°C (slow response system)
- Radiators: 1.0-1.5°C (faster response system)
- Unstable sensors: 1.5-2.0°C

### Entities

The integration creates the following entities:

#### Sensor
- `sensor.[name]_flow_temperature` - Calculated flow temperature
  
#### Number Entities
- `number.[name]_curve_slope` - Curve Slope
- `number.[name]_curve_level` - Curve Level
- `number.[name]_room_target_temperature` - Target Room Temperature
- `number.[name]_min_flow_temperature` - Min Flow Temperature
- `number.[name]_max_flow_temperature` - Max Flow Temperature
- `number.[name]_hysteresis` - Hysteresis
- `number.[name]_room_influence` - Room Influence (only with room sensor)
  
#### Select Entity
- `select.[name]_calculation_mode` - Calculation Mode

#### Switch Entity
- `switch.[name]_room_temperature_feedback` - Room Temperature Feedback (only with room sensor)

### Sensor Attributes

The flow temperature sensor provides additional attributes:

```yaml
outdoor_temperature: 5.2
room_temperature_actual: 21.3  # if room sensor configured
room_influence: 1.0  # if room sensor configured
room_feedback: false  # if room sensor configured
curve_slope: 1.4
curve_level: 0.0
room_temperature_target: 20.0
min_flow_temperature: 20.0
max_flow_temperature: 75.0
calculation_mode: classic
hysteresis: 1.0
outdoor_sensor: sensor.outdoor_temp
room_sensor: sensor.living_room_temp  # if configured
```

### Example Automation

```yaml
automation:
  - alias: "Adjust heating curve in winter"
    trigger:
      - platform: numeric_state
        entity_id: sensor.outdoor_temp
        below: 0
    action:
      - service: number.set_value
        target:
          entity_id: number.heating_curve_curve_slope
        data:
          value: 1.6
```

### Lovelace Card

The integration ships with a custom Lovelace card (`heating-curve-card`) that plots your heating curve as a graph, including the current operating point and the hysteresis band around it, plus a style editor (curve color, point color, grid toggle).

**Setup (one-time, after installing/updating the integration):**

1. Go to Settings → Dashboards → ⋮ (top right) → Resources
2. Click "Add Resource"
3. URL: `/heating_curve_calculator/heating-curve-card.js`
4. Resource type: **JavaScript Module**
5. Save, then reload the dashboard once

Then add the card itself, either via the visual card picker ("Heating Curve Card") or manually:

```yaml
type: custom:heating-curve-card
entity: sensor.heating_curve_vorlauftemperatur
title: Heating Curve
```

| Option        | Description                                        | Default     |
| ------------- | --------------------------------------------------- | ----------- |
| `entity`      | The flow temperature sensor entity (required)        | -           |
| `title`       | Card title                                           | `Heizkurve` |
| `min_outdoor` | Left edge of the graph's outdoor temperature axis (°C) | `-20`     |
| `max_outdoor` | Right edge of the graph's outdoor temperature axis (°C) | `20`     |
| `curve_color` | Curve line color (set via the visual editor's Style section) | theme default |
| `point_color` | Current-point marker color (via the visual editor)   | theme default |
| `show_grid`   | Show/hide the background grid lines                  | `true`      |

The graph shows the calculated curve across the configured outdoor temperature range, dashed lines for min/max flow temperature, and a marker with a shaded band for the current flow temperature ± hysteresis. Curve Level and Hysteresis are shown in Kelvin (K), since they represent temperature *differences*, not absolute temperatures. The card automatically follows Home Assistant's configured language (English/German) and unit system (°C/°F).

<p align="center">
  <img src="heating_curve_card.png" width="500" alt="Heating Curve Card">
</p>

### Support

- 🐛 [Report Issues](https://github.com/Ye4ck/heating_curve_calculator/issues)

---

## Deutsch

Eine Home Assistant Custom Integration zur Berechnung der optimalen Vorlauftemperatur basierend auf der Außentemperatur mittels einer Heizkurve mit Hysterese.

### Funktionen

- 🌡️ **Dynamische Vorlauftemperatur-Berechnung** - Berechnet automatisch die optimale Vorlauftemperatur basierend auf den Außenbedingungen
- 📊 **Zwei Berechnungsmodi**:
  - Klassischer Modus (basierend auf Raum-Solltemperatur)
  - Exponent-Modus (EN-442-Heizkörperkurve)
- 🔁 **Raumtemperatur-Rückkopplung** - Optionaler Schalter, der die Vorlauftemperatur in jedem Modus anhand der tatsächlichen Raumtemperatur korrigiert
- 🎚️ **Vollständig anpassbare Parameter** - Alle Parameter können über Number- und Select-Entitäten angepasst werden
- 🔄 **Hysterese-Unterstützung** - Verhindert häufige Temperaturänderungen und reduziert Verschleiß der Heizungsanlage
- 🎛️ **Echtzeit-Updates** - Änderungen wirken sofort ohne Neustart
- 🌐 **Mehrsprachige Unterstützung** - Englische und deutsche Übersetzungen enthalten
- 📈 **Eigene Lovelace Card** - Visualisiert die Heizkurve als Graph mit Style-Editor (Farben, Gitterlinien ein/aus)

### Installation

### HACS (empfohlen)

1. Stelle sicher, dass [HACS](https://hacs.xyz/) installiert ist
2. Öffne HACS → ⋮ → Custom repositories
3. Füge hinzu: `https://github.com/Ye4ck/heating_curve_calculator`
4. Kategorie: **Integration**
5. Suche nach "Heating Curve Calculator" und installiere es
6. Starte Home Assistant neu
7. Füge die Integration über Einstellungen → Geräte & Dienste hinzu

#### Manuelle Installation

1. Kopiere den Ordner `custom_components/heating_curve` in dein Home Assistant `custom_components` Verzeichnis
2. Starte Home Assistant neu
3. Füge die Integration über Einstellungen → Geräte & Dienste → Integration hinzufügen → "Heating Curve Calculator" hinzu

### Konfiguration

#### Ersteinrichtung

Bei der Einrichtung musst du nur konfigurieren:

- **Name** - Ein freundlicher Name für deine Heizkurve
- **Außentemperatur-Sensor** - Dein Außentemperatursensor (erforderlich)
- **Raumtemperatur-Sensor** - Optionaler Sensor für Raumtemperatur-Rückkopplung

#### Anpassbare Parameter (Number-Entitäten)

Alle Heizparameter können jederzeit über die erstellten Number-Entitäten angepasst werden:

| Entität | Beschreibung | Bereich | Standard | Einheit |
|---------|--------------|---------|----------|---------|
| Heizkurven-Steilheit | Steilheit der Heizkurve | 0.1 - 5.0 | 1.4 | - |
| Heizkurven-Niveau | Parallelverschiebung der Heizkurve | -20.0 - 20.0 | 0.0 | °C |
| Raum-Solltemperatur | Gewünschte Raumtemperatur | 15.0 - 25.0 | 20.0 | °C |
| Min. Vorlauftemperatur | Minimale Vorlauftemperatur | 15.0 - 50.0 | 20.0 | °C |
| Max. Vorlauftemperatur | Maximale Vorlauftemperatur | 40.0 - 90.0 | 75.0 | °C |
| Hysterese | Schwellwert für Temperaturänderung | 0.0 - 5.0 | 1.0 | K |
| Raumeinfluss | Gewichtung der Raumabweichung (nur mit Raumsensor) | 0.1 - 5.0 | 1.0 | - |

#### Berechnungsmodus (Select-Entität)

- **Klassisch** - Lineare Kurve basierend auf der Raum-Solltemperatur
- **Exponent** - Exponent (EN-442-Heizkörperkurve)

#### Raumtemperatur-Rückkopplung (Schalter-Entität)

- **Raumtemperatur-Rückkopplung** - Wenn aktiviert, wird zusätzlich zum aktiven Berechnungsmodus `Raumeinfluss × (T_raum_soll - T_raum_ist)` zur Vorlauftemperatur addiert. Benötigt einen Raumsensor.

### Funktionsweise

#### Heizkurven-Formel

**Klassischer Modus:**
```
T_vorlauf = T_raum_soll + Steilheit × (T_raum_soll - T_außen) + Niveau
```

**Exponent-Modus:**
```
diff = max(T_raum_soll - T_außen, 0.0)
T_vorlauf = T_raum_soll + Steilheit × 20 × (diff / 20)^(1 / 1.3) + Niveau
```

Wendet einen Heizkörper-Exponenten von 1/1.3 (~0.77) an, um die reale Wärmeabgabe von Heizkörpern abzubilden — fällt stark ab, wenn sich die Außentemperatur der Raum-Solltemperatur nähert.

**Raumtemperatur-Rückkopplung (optional, in jedem Modus):**
```
T_vorlauf = T_vorlauf + Faktor × (T_raum_soll - T_raum_ist)
```

Ist der Raum kälter als der Sollwert, steigt die Vorlauftemperatur; ist er wärmer, sinkt sie. `Faktor` ist der **Raumeinfluss** (Standard 1.0, dimensionslos): bei 1.0 ändert jedes Kelvin Raumabweichung die Vorlauftemperatur um 1 K. Die Number-Entität Raumeinfluss und der Schalter Raumtemperatur-Rückkopplung existieren nur, wenn ein Raumsensor konfiguriert ist.

Das Ergebnis wird zwischen minimaler und maximaler Vorlauftemperatur begrenzt.

#### Hysterese

Die Hysterese verhindert zu häufige Änderungen der Vorlauftemperatur:

- Die berechnete Vorlauftemperatur ändert sich nur, wenn die Differenz den Hysterese-Wert überschreitet
- Beispiel mit 1.0°C Hysterese:
  - Aktuell: 45.0°C, Berechnet: 45.5°C → **Keine Änderung** (< 1.0°C Differenz)
  - Aktuell: 45.0°C, Berechnet: 46.2°C → **Änderung auf 46.2°C** (≥ 1.0°C Differenz)

**Vorteile:**
- Reduziert Ein/Aus-Zyklen der Heizung
- Verlängert Lebensdauer der Komponenten
- Stabileres Heizverhalten
- Geringerer Energieverbrauch

**Empfohlene Einstellungen:**
- Fußbodenheizung: 0.5-1.0°C (träges System)
- Radiatoren: 1.0-1.5°C (schnelleres System)
- Instabile Sensoren: 1.5-2.0°C

### Entitäten

Die Integration erstellt folgende Entitäten:

#### Sensor
- `sensor.[name]_vorlauftemperatur` - Berechnete Vorlauftemperatur

#### Number-Entitäten
- `number.[name]_heizkurven_steilheit` - Heizkurven-Steilheit
- `number.[name]_heizkurven_niveau` - Heizkurven-Niveau
- `number.[name]_raum_solltemperatur` - Raum-Solltemperatur
- `number.[name]_min_vorlauftemperatur` - Min. Vorlauftemperatur
- `number.[name]_max_vorlauftemperatur` - Max. Vorlauftemperatur
- `number.[name]_hysterese` - Hysterese
- `number.[name]_raumeinfluss` - Raumeinfluss (nur mit Raumsensor)

#### Select-Entität
- `select.[name]_berechnungsmodus` - Berechnungsmodus

#### Schalter-Entität
- `switch.[name]_raumtemperatur_rueckkopplung` - Raumtemperatur-Rückkopplung (nur mit Raumsensor)

### Sensor-Attribute

Der Vorlauftemperatur-Sensor bietet zusätzliche Attribute:

```yaml
outdoor_temperature: 5.2
room_temperature_actual: 21.3  # falls Raumsensor konfiguriert
room_influence: 1.0  # falls Raumsensor konfiguriert
room_feedback: false  # falls Raumsensor konfiguriert
curve_slope: 1.4
curve_level: 0.0
room_temperature_target: 20.0
min_flow_temperature: 20.0
max_flow_temperature: 75.0
calculation_mode: classic
hysteresis: 1.0
outdoor_sensor: sensor.outdoor_temp
room_sensor: sensor.living_room_temp  # falls konfiguriert
```

### Beispiel-Automatisierung

```yaml
automation:
  - alias: "Heizkurve im Winter anpassen"
    trigger:
      - platform: numeric_state
        entity_id: sensor.outdoor_temp
        below: 0
    action:
      - service: number.set_value
        target:
          entity_id: number.heating_curve_heizkurven_steilheit
        data:
          value: 1.6
```

### Lovelace Card

Die Integration bringt eine eigene Lovelace Card (`heating-curve-card`) mit, die deine Heizkurve als Graph darstellt - inklusive aktuellem Betriebspunkt, Hysterese-Band und einem Style-Editor (Kurvenfarbe, Punktfarbe, Gitterlinien ein/aus).

**Einrichtung (einmalig, nach Installation/Update der Integration):**

1. Einstellungen → Dashboards → ⋮ (oben rechts) → Ressourcen
2. "Ressource hinzufügen" klicken
3. URL: `/heating_curve_calculator/heating-curve-card.js`
4. Ressourcentyp: **JavaScript-Modul**
5. Speichern, danach das Dashboard einmal neu laden

Danach die Card selbst hinzufügen, entweder über den visuellen Card-Picker ("Heating Curve Card") oder manuell:

```yaml
type: custom:heating-curve-card
entity: sensor.heizkurve_vorlauftemperatur
title: Heizkurve
```

| Option        | Beschreibung                                            | Standard      |
| ------------- | -------------------------------------------------------- | ------------- |
| `entity`      | Die Vorlauftemperatur-Sensor-Entität (erforderlich)       | -             |
| `title`       | Titel der Card                                            | `Heizkurve`   |
| `min_outdoor` | Linker Rand der Außentemperatur-Achse im Graph (°C)       | `-20`         |
| `max_outdoor` | Rechter Rand der Außentemperatur-Achse im Graph (°C)      | `20`          |
| `curve_color` | Farbe der Kurvenlinie (über den Style-Bereich im Editor)  | Theme-Standard |
| `point_color` | Farbe des aktuellen-Punkt-Markers (über den Editor)       | Theme-Standard |
| `show_grid`   | Gitterlinien im Hintergrund ein-/ausblenden                | `true`        |

Der Graph zeigt die berechnete Kurve über den eingestellten Außentemperaturbereich, gestrichelte Linien für Min./Max.-Vorlauftemperatur sowie einen Marker mit schattiertem Band für die aktuelle Vorlauftemperatur ± Hysterese. Niveau und Hysterese werden in Kelvin (K) angezeigt, da es sich um Temperatur-*Differenzen* handelt, nicht um absolute Temperaturen. Die Card folgt automatisch der in Home Assistant eingestellten Sprache (Deutsch/Englisch) und dem Einheitensystem (°C/°F).

<p align="center">
  <img src="heating_curve_card.png" width="500" alt="Heating Curve Card">
</p>

### Support

- 🐛 [Probleme melden](https://github.com/Ye4ck/heating_curve_calculator/issues)
