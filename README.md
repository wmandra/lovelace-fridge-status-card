# Fridge Status Card

A Home Assistant dashboard card for a refrigerator, in one card: the fridge and
freezer temperatures with their doors, the water filter, the ice makers, and
optional groups for setpoints, cooling modes, sound and alerts. Give it one
entity prefix and it finds the entities itself; any of them can be set by hand.

It was written for a Samsung Family Hub (the SmartThings integration), whose
entity ids all share one prefix, but nothing in it is specific to that
refrigerator. Entities that do not exist are left out.

> **Status:** early release. Options may change between versions.

## Features

- Ten groups that can each be shown or hidden: fridge and freezer, flex zone,
  setpoints, water filter, ice makers, ice quiet hours, cooling modes, door and
  light features, sound, and alerts. The order of `show` is the order on the card.
- Entities are found from one `prefix`. Every entity can be replaced.
- Every item takes a name and an icon: plain text, or a composable name (area,
  device, entity and text parts). Any item can be hidden with `show: false`.
- Fridge and freezer tiles with the name next to the icon, and left, center or
  right text alignment.
- Switches are toggles. Tapping a name, value or status opens more-info.
  `disable_tap_actions` turns every tap off.
- A normal `ha-card` that follows your theme, or `background: false` for no
  background at all, to sit inside another panel.
- Visual editor with a tab for every group.
- Live preview in the card picker (it finds your fridge by itself).

## Installation

### HACS (custom repository)

1. In HACS, add `https://github.com/wmandra/lovelace-fridge-status-card` as a
   custom repository with the dashboard (frontend) category.
2. Install **Fridge Status Card** and reload the browser.

### Manual

1. Copy `lovelace-fridge-status-card.js` into your `config/www/` folder.
2. Add it as a dashboard resource of type *JavaScript module*:
   `/local/lovelace-fridge-status-card.js`.

## Configuration

Minimal. This shows the fridge and freezer, the filter and the ice makers:

```yaml
type: custom:fridge-status-card
prefix: kitchen_refrigerator
```

More groups, no background, and nothing tappable:

```yaml
type: custom:fridge-status-card
prefix: kitchen_refrigerator
show: [compartments, filter, ice, setpoints, cooling]
background: false
disable_tap_actions: true
```

### Card options

| Option | Default | Description |
| --- | --- | --- |
| `prefix` | none | The shared start of the entity ids, for example `kitchen_refrigerator`. A trailing `_` is ignored. Without it only entities you set by hand are shown. |
| `show` | `[compartments, filter, ice]` | The groups to show, in this order. A single group can be given as text. |
| `background` | `true` | `false` removes the card's background, blur, border and shadow. |
| `disable_tap_actions` | `false` | `true` makes nothing tappable: no more-info, no switches, no reset button. |

### Groups

Each group has its own key, holding its options and its items. An item is an
entity id, or a mapping with `entity`, `name` and `icon`. An item whose entity is
left out is found from the prefix as `<domain>.<prefix>_<suffix>`; if that entity
does not exist the item is not shown.

| Group | Items (suffix after the prefix) | Shown by default |
| --- | --- | --- |
| `compartments` | `fridge` (`sensor.…_fridge_temperature`, door `binary_sensor.…_fridge_door_open`), `freezer` (`…_freezer_temperature`, `…_freezer_door_open`) | yes |
| `flex_zone` | `mode` (`select.…_flex_zone_mode`), `door` (`binary_sensor.…_flex_zone_door_open`) | no |
| `setpoints` | `fridge` (`number.…_fridge_setpoint`), `freezer` (`number.…_freezer_setpoint`) | no |
| `filter` | `usage` (`sensor.…_filter_usage`), `status` (`sensor.…_filter_status`), `reset` (`button.…_reset_water_filter`) | yes |
| `ice` | every `switch.…_<type>_enabled` that has a `sensor.…_<type>_making_status` | yes |
| `quiet_hours` | `switch` (`switch.…_nighttime_ice_quiet_mode`), `start` and `end` (`time.…_nighttime_ice_quiet_mode_start` and `_end`) | no |
| `cooling` | `rapid_fridge`, `rapid_freezing`, `ai_energy_mode`, `defrost_delay` (all `switch.…`) | no |
| `features` | `auto_door_opener`, `autofill_pitcher`, `brighten_gradually` (all `switch.…`) | no |
| `sound` | `mode` (`select.…_sound_mode`), `volume` (`number.…_sound_volume`), `output` (`sensor.…_sound_output`), `alarm_muted` (`binary_sensor.…_alarm_in_mute`) | no |
| `alerts` | `alarm_code` (`sensor.…_alarm_code`), `defrost_active` (`binary_sensor.…_defrost_active`), `firmware_update` (`binary_sensor.…_firmware_update_available`) | no |

Switches are shown as toggles. The other groups show the entity's formatted
state, so enum values appear as Home Assistant translates them. The door
sensors, and the defrost, alarm and firmware items, are colored when they are
open or active.

### Hiding items

Any item takes `show: false`, which hides just that item and leaves the rest of
its group. A group whose items are all hidden is not drawn.

```yaml
filter:
  reset:
    show: false          # no Reset filter button
compartments:
  fridge:
    show_door: false     # no door line under the fridge temperature
```

Ice makers found from the prefix cannot be hidden one by one; list the ones you
want under `ice.items` (see below) and add `show: false` to any you do not.

### Names and icons

Every item takes a name and an icon:

```yaml
cooling:
  rapid_fridge:
    name: Fast chill
    icon: mdi:flash
```

The name is text, or a composable name: area, device, entity, floor and text
parts joined with spaces. A name that ends up empty falls back to the default.

```yaml
compartments:
  fridge:
    name:
      - type: area
      - type: text
        text: fridge
```

The visual editor uses Home Assistant's own name selector for this.

### Fridge and freezer

```yaml
compartments:
  align: left        # left | center | right
  open_text: Door open
  closed_text: Door closed
  open_color: red    # CSS color or theme name; default var(--error-color)
  closed_color: green
  fridge:
    entity: sensor.my_fridge_temperature
    door: binary_sensor.my_fridge_door
    name: Refrigerator
    icon: mdi:fridge
    align: center    # this tile only
  freezer: {}
```

The name sits next to the icon, with the temperature below it and the door line
under that. `align` moves all three. Tapping the name or temperature opens the
temperature sensor, and tapping the door line opens the door sensor.

### Water filter

The usage is shown as a percentage with a bar, and the status sensor's formatted
state under it. The Reset button calls `button.press` after asking you to
confirm. A usage sensor with no unit gets a `%`.

### Ice makers

Every `switch.<prefix>_<type>_enabled` with a matching
`sensor.<prefix>_<type>_making_status` is an ice maker. The row is named after
the switch, with a "Currently: …" line from the status sensor.

```yaml
ice:
  status_label: Currently    # "" shows just the status
  items:                     # optional: replaces the ones found from the prefix
    - switch: switch.kitchen_refrigerator_cubed_ice_enabled
      status: sensor.kitchen_refrigerator_cubed_ice_making_status
      name: Cubes
      icon: mdi:cube-outline
```

`ice` can also be a plain list of items.

### Theme variables

| Variable | Default | What it sets |
| --- | --- | --- |
| `--fridge-status-card-padding` | `8px 16px` | Space inside the card. |
| `--fridge-status-card-state-size` | `30px` | Temperature size. |
| `--fridge-status-card-name-size` | `15px` | Fridge and freezer name size. |
| `--fridge-status-card-status-size` | `14px` | Door line size. |
| `--fridge-status-card-row-size` | `14px` | Row and value text size. |
| `--fridge-status-card-sub-size` | `13px` | The ice "Currently" line size. |
| `--fridge-status-card-filter-size` | `18px` | Filter percentage size. |
| `--fridge-status-card-secondary-text-color` | `--secondary-text-color` | Labels and secondary lines. |
| `--fridge-status-card-divider-color` | `--divider-color` | Lines between groups. |
| `--fridge-status-card-closed-color` | `--success-color` | Closed doors. |
| `--fridge-status-card-open-color` | `--error-color` | Open doors. |
| `--fridge-status-card-warning-color` | `--warning-color` | Active alerts. |
| `--fridge-status-card-toggle-color` | `--primary-color` | A switch that is on. |
| `--fridge-status-card-toggle-off-color` | gray | A switch that is off. |
| `--fridge-status-card-filter-color` | `--primary-color` | Filter percentage and bar. |
| `--fridge-status-card-bar-color` | the filter color | The filled part of the bar. |
| `--fridge-status-card-bar-background` | `--glass-tile-background`, then a gray | The bar's track. |

Colors in the options accept a bare theme color name (`red`, `primary`), which
maps to `var(--<name>-color)`, or any CSS color.

### Replacing a stack of cards with card-mod

A panel built from entity-status cards, an entities card and a bar card, all
restyled with card-mod, becomes:

```yaml
type: custom:fridge-status-card
prefix: kitchen_refrigerator
show: [compartments, filter, ice]
background: false
```

## Visual editor

The editor has a General tab (prefix, background, disable tap actions) and one
tab for each group. A dot on a tab means the group is shown. Each group tab has a
Show switch and, for every item, its own Show switch, an entity, a name and an icon. The Ice makers
tab lists the ice makers when you want to change them, with buttons to add one,
remove one, or go back to finding them from the prefix.

## Development

The browser tests use Playwright with a stubbed `hass` object:

```sh
pip install playwright
playwright install chromium
python tests/test_card.py
```

## License

[MIT](LICENSE)

---

Developed with the assistance of Claude.ai.
