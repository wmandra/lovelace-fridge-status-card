# Fridge status card: theme variables

Set these in a theme (under the theme's name in `themes.yaml`) or with card-mod. Each one falls back to the default shown, so you only set what you want to change. An option on the card wins over a theme variable where one is noted. Colors in the card's options accept a bare theme color name (`red`, `primary`), which is mapped to the theme color variable.

## Layout and text

| Variable | Default | What it does |
| --- | --- | --- |
| `--fridge-status-card-padding` | `8px 16px` | Space inside the card. |
| `--fridge-status-card-name-size` | `15px` | Font size of the fridge and freezer name. |
| `--fridge-status-card-state-size` | `30px` | Font size of the temperature. |
| `--fridge-status-card-status-size` | `14px` | Font size of the door line. |
| `--fridge-status-card-row-size` | `14px` | Font size of row labels and values. |
| `--fridge-status-card-sub-size` | `13px` | Font size of the ice maker's "Currently" line. |
| `--fridge-status-card-filter-size` | `18px` | Font size of the filter percentage. |
| `--fridge-status-card-secondary-text-color` | `--secondary-text-color` | Color of labels, secondary lines and the outline of a button. |
| `--fridge-status-card-divider-color` | `--divider-color`, then a translucent gray | Color of the lines between groups. |

## Door and alert colors

| Variable | Default | What it does |
| --- | --- | --- |
| `--fridge-status-card-closed-color` | `--success-color` | Color of a closed door. |
| `--fridge-status-card-open-color` | `--error-color` | Color of an open door. |
| `--fridge-status-card-warning-color` | `--warning-color` | Color of an active alert. |

## Switches, filter and bar

| Variable | Default | What it does |
| --- | --- | --- |
| `--fridge-status-card-toggle-color` | `--primary-color` | Color of a switch that is on. |
| `--fridge-status-card-toggle-off-color` | `rgba(127, 127, 127, 0.4)` | Color of a switch that is off. |
| `--fridge-status-card-filter-color` | `--primary-color` | Color of the filter percentage and the filled part of its bar. |
| `--fridge-status-card-bar-color` | the filter color | Color of the filled part of the bar, when you want it different from the filter text. |
| `--fridge-status-card-bar-background` | `--glass-tile-background` if your theme sets it, else `rgba(127, 127, 127, 0.25)` | Color of the bar's track. `--glass-tile-background` is an older variable name that current themes no longer define. |

[Back to the README](README.md)
