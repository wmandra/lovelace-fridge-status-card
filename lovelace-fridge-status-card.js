// fridge-status-card
// One card for a refrigerator: temperatures and doors, the water filter, the
// ice makers, and optional groups of settings and status. Entities are found
// from a shared prefix (kitchen_refrigerator), and any of them can be set by
// hand.
//
//   type: custom:fridge-status-card
//   prefix: kitchen_refrigerator
//   show: [compartments, filter, ice]   # which groups, in this order
//   background: true                    # false removes the card background
//   disable_tap_actions: false          # true: nothing in the card is tappable
//
// Groups: compartments, flex_zone, setpoints, filter, ice, quiet_hours,
// cooling, features, sound, alerts. Each can have its own settings, and every
// item in it takes an entity, a name and an icon:
//
//   compartments:
//     align: left                       # left | center | right
//     fridge: { entity: sensor.x, door: binary_sensor.y, name: Fridge, icon: mdi:fridge }
//
// Any item can be hidden with `show: false`. See the README for every option.

const GROUPS = [
  "compartments",
  "flex_zone",
  "setpoints",
  "filter",
  "ice",
  "quiet_hours",
  "cooling",
  "features",
  "sound",
  "alerts",
];
const DEFAULT_SHOW = ["compartments", "filter", "ice"];

const GROUP_TITLES = {
  compartments: "Fridge and freezer",
  flex_zone: "Flex zone",
  setpoints: "Setpoints",
  filter: "Water filter",
  ice: "Ice makers",
  quiet_hours: "Ice quiet hours",
  cooling: "Cooling modes",
  features: "Door and light features",
  sound: "Sound",
  alerts: "Alerts and updates",
};

// Every item: its domain `d`, the entity id suffix `s` (after the prefix), a
// default name and an optional default icon. `door` marks a door sensor.
const CATALOG = {
  compartments: {
    fridge: { d: "sensor", s: "fridge_temperature", name: "Refrigerator", icon: "mdi:fridge", door: { d: "binary_sensor", s: "fridge_door_open" } },
    freezer: { d: "sensor", s: "freezer_temperature", name: "Freezer", icon: "mdi:snowflake", door: { d: "binary_sensor", s: "freezer_door_open" } },
  },
  flex_zone: {
    mode: { d: "select", s: "flex_zone_mode", name: "Flex zone", icon: "mdi:fridge-variant" },
    door: { d: "binary_sensor", s: "flex_zone_door_open", name: "Flex zone door", door: true },
  },
  setpoints: {
    fridge: { d: "number", s: "fridge_setpoint", name: "Fridge setpoint" },
    freezer: { d: "number", s: "freezer_setpoint", name: "Freezer setpoint" },
  },
  filter: {
    usage: { d: "sensor", s: "filter_usage", name: "Filter usage" },
    status: { d: "sensor", s: "filter_status", name: "Filter status" },
    reset: { d: "button", s: "reset_water_filter", name: "Reset filter" },
  },
  quiet_hours: {
    switch: { d: "switch", s: "nighttime_ice_quiet_mode", name: "Nighttime quiet mode", icon: "mdi:weather-night" },
    start: { d: "time", s: "nighttime_ice_quiet_mode_start", name: "Quiet mode starts" },
    end: { d: "time", s: "nighttime_ice_quiet_mode_end", name: "Quiet mode ends" },
  },
  cooling: {
    rapid_fridge: { d: "switch", s: "rapid_fridge", name: "Rapid fridge" },
    rapid_freezing: { d: "switch", s: "rapid_freezing", name: "Rapid freezing" },
    ai_energy_mode: { d: "switch", s: "ai_energy_mode", name: "AI energy mode" },
    defrost_delay: { d: "switch", s: "defrost_delay", name: "Defrost delay" },
  },
  features: {
    auto_door_opener: { d: "switch", s: "auto_door_opener", name: "Auto door opener" },
    autofill_pitcher: { d: "switch", s: "autofill_pitcher", name: "Autofill pitcher" },
    brighten_gradually: { d: "switch", s: "brighten_gradually", name: "Brighten gradually" },
  },
  sound: {
    mode: { d: "select", s: "sound_mode", name: "Sound mode" },
    volume: { d: "number", s: "sound_volume", name: "Volume" },
    output: { d: "sensor", s: "sound_output", name: "Output" },
    alarm_muted: { d: "binary_sensor", s: "alarm_in_mute", name: "Alarm muted" },
  },
  alerts: {
    alarm_code: { d: "sensor", s: "alarm_code", name: "Alarm", warn: "code" },
    defrost_active: { d: "binary_sensor", s: "defrost_active", name: "Defrosting", warn: "on" },
    firmware_update: { d: "binary_sensor", s: "firmware_update_available", name: "Firmware update", warn: "on" },
  },
};

const ALIGNS = ["left", "center", "right"];
const KIND = {
  toggles: ["quiet_hours", "cooling", "features"],
  values: ["flex_zone", "setpoints", "sound", "alerts"],
};

function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// Bare color names from the color picker (red, primary, ...) map to the theme
// variable. Anything else (var(...), hex, rgb, ...) is used as given.
function cssColor(value) {
  if (typeof value !== "string" || !value) return "";
  const passthrough = ["transparent", "inherit", "currentcolor", "initial", "unset"];
  if (/^[a-z]+(-[a-z]+)*$/i.test(value) && !passthrough.includes(value.toLowerCase())) {
    return `var(--${value}-color)`;
  }
  return value;
}

// An item is an entity id, or { entity, name, icon, ... }.
function asItem(raw) {
  if (typeof raw === "string") return { entity: raw };
  if (raw && typeof raw === "object" && !Array.isArray(raw)) return raw;
  return {};
}

function groupConfig(config, group) {
  const raw = config[group];
  if (group === "ice") {
    if (Array.isArray(raw)) return { items: raw };
    return raw && typeof raw === "object" ? raw : {};
  }
  return raw && typeof raw === "object" && !Array.isArray(raw) ? raw : {};
}

class FridgeStatusCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = null;
    this._hass = undefined;
    this._snapshot = null;
  }

  setConfig(config) {
    if (!config || typeof config !== "object") {
      throw new Error("fridge-status-card: missing configuration.");
    }
    if (config.prefix !== undefined && config.prefix !== null && typeof config.prefix !== "string") {
      throw new Error("fridge-status-card: 'prefix' must be text, for example kitchen_refrigerator.");
    }
    if (config.show !== undefined && config.show !== null) {
      const list = Array.isArray(config.show) ? config.show : [config.show];
      for (const g of list) {
        if (!GROUPS.includes(g)) {
          throw new Error(`fridge-status-card: 'show' has an unknown group '${g}'. Use ${GROUPS.join(", ")}.`);
        }
      }
    }
    const compartments = groupConfig(config, "compartments");
    for (const where of [compartments, asItem(compartments.fridge), asItem(compartments.freezer)]) {
      if (where.align !== undefined && !ALIGNS.includes(where.align)) {
        throw new Error("fridge-status-card: 'align' must be left, center or right.");
      }
    }
    this._config = config;
    this._snapshot = null;
    this._build();
    if (this._hass) this._update();
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._config || !this._body) return;
    const ids = this._collect();
    const states = ids.map((id) => hass.states[id]);
    const prev = this._snapshot;
    if (prev && prev.ids.join() === ids.join() && prev.states.every((s, i) => s === states[i])) return;
    this._snapshot = { ids, states };
    this._update();
  }

  getCardSize() {
    return Math.max(2, this._shown().length * 2);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 4 };
  }

  // ---- configuration lookups ----
  _shown() {
    const raw = this._config.show;
    if (raw === undefined || raw === null) return DEFAULT_SHOW;
    return Array.isArray(raw) ? raw : [raw];
  }

  _prefix() {
    const p = this._config.prefix;
    return typeof p === "string" && p.trim() ? p.trim().replace(/_+$/, "") : "";
  }

  _derive(def) {
    const p = this._prefix();
    return p ? `${def.d}.${p}_${def.s}` : "";
  }

  // The entity of one item: the configured one, or the one found from the
  // prefix. An item found from the prefix that does not exist is left out.
  _resolve(raw, def) {
    const cfg = asItem(raw);
    if (cfg.show === false) return null;
    const explicit = typeof cfg.entity === "string" && cfg.entity !== "";
    const id = explicit ? cfg.entity : this._derive(def);
    if (!id) return null;
    if (!explicit && !this._hass?.states?.[id]) return null;
    return { id, cfg, def };
  }

  _item(group, key) {
    return this._resolve(groupConfig(this._config, group)[key], CATALOG[group][key]);
  }

  // The door sensor next to a temperature.
  _door(group, key) {
    const parent = asItem(groupConfig(this._config, group)[key]);
    if (parent.show_door === false) return null;
    const def = CATALOG[group][key].door;
    return this._resolve({ entity: parent.door }, def);
  }

  _iceItems() {
    const c = groupConfig(this._config, "ice");
    const states = this._hass?.states || {};
    if (Array.isArray(c.items)) {
      return c.items
        .map((raw) => {
          const cfg = asItem(raw);
          const sw = cfg.switch;
          if (cfg.show === false || typeof sw !== "string" || !sw) return null;
          return { cfg, switch: sw, status: typeof cfg.status === "string" ? cfg.status : "" };
        })
        .filter(Boolean);
    }
    const p = this._prefix();
    if (!p) return [];
    const start = `switch.${p}_`;
    return Object.keys(states)
      .filter((id) => id.startsWith(start) && id.endsWith("_enabled"))
      .sort()
      .map((id) => {
        const base = id.slice(start.length, -"_enabled".length);
        const status = `sensor.${p}_${base}_making_status`;
        return states[status] ? { cfg: {}, switch: id, status, base } : null;
      })
      .filter(Boolean);
  }

  // Every entity the shown groups read, so the card redraws only when one of them changes.
  _collect() {
    const ids = [];
    for (const g of this._shown()) {
      if (g === "ice") {
        for (const it of this._iceItems()) ids.push(it.switch, it.status);
        continue;
      }
      for (const key of Object.keys(CATALOG[g])) {
        const it = this._item(g, key);
        if (it) ids.push(it.id);
        if (g === "compartments") {
          const d = this._door(g, key);
          if (d) ids.push(d.id);
        }
      }
    }
    return ids.filter(Boolean);
  }

  // ---- names, icons, values ----
  // A plain string, or a composable name (area, device, entity, floor and text
  // parts joined with spaces). Falls back to the default.
  _name(cfgName, id, fallback) {
    if (typeof cfgName === "string" && cfgName !== "") return cfgName;
    const parts = Array.isArray(cfgName) ? cfgName : cfgName && typeof cfgName === "object" ? [cfgName] : null;
    if (!parts) return fallback;
    const h = this._hass;
    const friendly = h?.states?.[id]?.attributes?.friendly_name ?? id;
    const reg = h?.entities?.[id];
    const dev = reg?.device_id ? h?.devices?.[reg.device_id] : undefined;
    const areaId = reg?.area_id ?? dev?.area_id;
    const area = areaId ? h?.areas?.[areaId] : undefined;
    const deviceName = dev ? dev.name_by_user || dev.name : undefined;
    const out = [];
    for (const part of parts) {
      let value;
      switch (part?.type) {
        case "area":
          value = area?.name;
          break;
        case "floor":
          value = area?.floor_id ? h?.floors?.[area.floor_id]?.name : undefined;
          break;
        case "device":
          value = deviceName;
          break;
        case "entity":
          value =
            reg?.name ||
            (deviceName && friendly.startsWith(`${deviceName} `) ? friendly.slice(deviceName.length + 1) : friendly);
          break;
        case "text":
          value = part.text;
          break;
        default:
          value = undefined;
      }
      if (value) out.push(value);
    }
    return out.length ? out.join(" ") : fallback;
  }

  _label(it, fallback) {
    return this._name(it.cfg.name, it.id, fallback ?? it.def.name);
  }

  _icon(it, fallback) {
    const st = this._hass?.states?.[it.id];
    return it.cfg.icon || fallback || it.def?.icon || st?.attributes?.icon || "";
  }

  _format(id) {
    const st = this._hass?.states?.[id];
    if (!st) return "—";
    if (typeof this._hass.formatEntityState === "function") {
      try {
        return this._hass.formatEntityState(st);
      } catch (e) {
        // Fall back to the raw state below.
      }
    }
    const unit = st.attributes?.unit_of_measurement;
    return unit ? `${st.state} ${unit}` : String(st.state);
  }

  _iconHtml(icon) {
    return icon ? `<ha-icon icon="${esc(icon)}"></ha-icon>` : "";
  }

  // ---- building ----
  _build() {
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; min-width: 0; }
        ha-card { display: block; box-sizing: border-box; padding: var(--fridge-status-card-padding, 8px 16px); overflow: hidden; }
        ha-card.nobg { background: none; backdrop-filter: none; -webkit-backdrop-filter: none; box-shadow: none; border: none; }
        .sec { padding: 10px 0; border-top: 1px solid var(--fridge-status-card-divider-color, var(--divider-color, rgba(127, 127, 127, 0.3))); }
        .sec:first-child { border-top: none; }
        .s { color: var(--fridge-status-card-secondary-text-color, var(--secondary-text-color)); }
        ha-icon { --mdc-icon-size: 20px; flex: none; margin-right: 8px; }
        [data-more], [data-press] { cursor: pointer; }
        [data-more]:focus-visible, [data-toggle]:focus-visible, [data-press]:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; border-radius: 4px; }
        .tiles { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 12px; }
        .tile { display: flex; flex-direction: column; align-items: flex-start; text-align: left; min-width: 0; }
        .tile.center { align-items: center; text-align: center; }
        .tile.right { align-items: flex-end; text-align: right; }
        .thead { display: flex; align-items: center; font-size: var(--fridge-status-card-name-size, 15px); }
        .thead ha-icon { --mdc-icon-size: 24px; }
        .temp { font-size: var(--fridge-status-card-state-size, 30px); line-height: 1.15; margin-top: 2px; }
        .door { font-size: var(--fridge-status-card-status-size, 14px); margin-top: 2px; }
        .closed { color: var(--fridge-status-card-closed-color, var(--success-color)); }
        .open { color: var(--fridge-status-card-open-color, var(--error-color)); }
        .warn { color: var(--fridge-status-card-warning-color, var(--warning-color)); }
        .row { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 34px; font-size: var(--fridge-status-card-row-size, 14px); }
        .lbl { display: inline-flex; align-items: center; min-width: 0; }
        .sub { font-size: var(--fridge-status-card-sub-size, 13px); padding: 0 0 4px 28px; }
        .sub.noicon { padding-left: 0; }
        .grid2 { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 16px; }
        .vc { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 30px; font-size: var(--fridge-status-card-row-size, 14px); }
        .sw { width: 36px; height: 20px; border-radius: 10px; background: var(--fridge-status-card-toggle-off-color, rgba(127, 127, 127, 0.4)); position: relative; flex: none; cursor: pointer; }
        .sw::after { content: ""; position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 50%; background: #fff; transition: left 0.15s; }
        .sw.on { background: var(--fridge-status-card-toggle-color, var(--primary-color)); }
        .sw.on::after { left: 18px; }
        .sw.off-line, .sw.fixed { cursor: default; }
        .sw.off-line { opacity: 0.4; }
        .fv { font-size: var(--fridge-status-card-filter-size, 18px); color: var(--fridge-status-card-filter-color, var(--primary-color)); }
        .bar { height: 10px; border-radius: 10px; margin: 8px 0 6px; background: var(--fridge-status-card-bar-background, var(--ha-color-fill-neutral-normal-resting, rgba(127, 127, 127, 0.25))); }
        .bar i { display: block; height: 100%; border-radius: 10px; background: var(--fridge-status-card-bar-color, var(--fridge-status-card-filter-color, var(--primary-color))); }
        .btn { font: inherit; font-size: 12px; padding: 3px 10px; border-radius: 6px; border: 1px solid var(--fridge-status-card-secondary-text-color, var(--secondary-text-color)); background: transparent; color: inherit; cursor: pointer; }
        .empty { padding: 12px 0; }
      </style>
      <ha-card><div class="body"></div></ha-card>`;
    this._card = this.shadowRoot.querySelector("ha-card");
    this._body = this.shadowRoot.querySelector(".body");
    this._card.classList.toggle("nobg", this._config.background === false);
    this._body.addEventListener("click", (ev) => this._click(ev));
    this._body.addEventListener("keydown", (ev) => {
      if (ev.key !== "Enter" && ev.key !== " ") return;
      const t = ev.target.closest("[data-more],[data-toggle],[data-press]");
      if (!t) return;
      ev.preventDefault();
      this._click(ev);
    });
  }

  _update() {
    if (!this._hass || !this._body) return;
    const parts = [];
    for (const g of this._shown()) {
      const html = this[`_r_${g}`]();
      if (html) parts.push(`<div class="sec" data-g="${g}">${html}</div>`);
    }
    this._body.innerHTML =
      parts.join("") ||
      `<div class="empty s">Nothing to show. Set <code>prefix</code> (for example kitchen_refrigerator) or list the entities.</div>`;
  }

  // ---- actions ----
  _click(ev) {
    const t = ev.target.closest("[data-more],[data-toggle],[data-press]");
    if (!t) return;
    if (t.dataset.toggle) {
      this._hass.callService("homeassistant", "toggle", { entity_id: t.dataset.toggle });
    } else if (t.dataset.press) {
      const name = t.dataset.label || "this";
      if (typeof window.confirm === "function" && !window.confirm(`Press "${name}"?`)) return;
      this._hass.callService("button", "press", { entity_id: t.dataset.press });
    } else if (t.dataset.more) {
      this.dispatchEvent(
        new CustomEvent("hass-more-info", { detail: { entityId: t.dataset.more }, bubbles: true, composed: true })
      );
    }
  }

  // Attributes that make an element tappable, unless taps are turned off.
  _more(id) {
    if (this._config.disable_tap_actions || !id) return "";
    return ` data-more="${esc(id)}" role="button" tabindex="0"`;
  }

  // ---- groups ----
  _r_compartments() {
    const c = groupConfig(this._config, "compartments");
    const openText = c.open_text ?? "Door open";
    const closedText = c.closed_text ?? "Door closed";
    const tiles = [];
    for (const key of ["fridge", "freezer"]) {
      const it = this._item("compartments", key);
      if (!it) continue;
      const align = ALIGNS.includes(it.cfg.align) ? it.cfg.align : ALIGNS.includes(c.align) ? c.align : "left";
      const door = this._door("compartments", key);
      let doorHtml = "";
      if (door) {
        const st = this._hass.states[door.id];
        const open = st?.state === "on";
        const known = st && st.state !== "unavailable" && st.state !== "unknown";
        const color = open ? cssColor(c.open_color) : cssColor(c.closed_color);
        const cls = !known ? "s" : open ? "open" : "closed";
        const text = !known ? this._format(door.id) : open ? openText : closedText;
        doorHtml = `<div class="door ${cls}"${color && known ? ` style="color:${esc(color)}"` : ""}${this._more(door.id)}>${esc(text)}</div>`;
      }
      tiles.push(`<div class="tile ${align}">
        <div class="thead"${this._more(it.id)}>${this._iconHtml(this._icon(it))}<span>${esc(this._label(it))}</span></div>
        <div class="temp"${this._more(it.id)}>${esc(this._format(it.id))}</div>
        ${doorHtml}</div>`);
    }
    return tiles.length ? `<div class="tiles">${tiles.join("")}</div>` : "";
  }

  _r_filter() {
    const usage = this._item("filter", "usage");
    const status = this._item("filter", "status");
    const reset = this._item("filter", "reset");
    if (!usage && !status && !reset) return "";
    let html = "";
    if (usage) {
      const st = this._hass.states[usage.id];
      const n = Number(st?.state);
      const pct = Number.isFinite(n) ? Math.max(0, Math.min(100, n)) : 0;
      const hasUnit = !!st?.attributes?.unit_of_measurement;
      const value = Number.isFinite(n) ? `${this._format(usage.id)}${hasUnit ? "" : "%"}` : this._format(usage.id);
      html += `<div class="row"><span class="lbl s"${this._more(usage.id)}>${this._iconHtml(this._icon(usage))}${esc(this._label(usage))}</span><span class="fv"${this._more(usage.id)}>${esc(value)}</span></div>
        <div class="bar"><i style="width:${pct}%"></i></div>`;
    }
    if (status || reset) {
      const label = reset ? this._label(reset) : "";
      html += `<div class="row"><span class="s"${this._more(status && status.id)}>${status ? esc(this._format(status.id)) : ""}</span>${
        reset
          ? `<button class="btn" ${this._config.disable_tap_actions ? "disabled" : `data-press="${esc(reset.id)}" data-label="${esc(label)}"`}>${esc(label)}</button>`
          : ""
      }</div>`;
    }
    return html;
  }

  _toggle(id, name, icon, extra = "") {
    const st = this._hass.states[id];
    const available = st && st.state !== "unavailable";
    const on = st?.state === "on";
    const locked = this._config.disable_tap_actions || !available;
    const attrs = locked
      ? ` aria-disabled="true"`
      : ` data-toggle="${esc(id)}" tabindex="0"`;
    return `<div class="row"><span class="lbl"${this._more(id)}>${this._iconHtml(icon)}${esc(name)}</span><span class="sw${on ? " on" : ""}${available ? "" : " off-line"}${this._config.disable_tap_actions ? " fixed" : ""}" role="switch" aria-checked="${on}" aria-label="${esc(name)}"${attrs}></span></div>${extra}`;
  }

  _r_ice() {
    const c = groupConfig(this._config, "ice");
    const label = c.status_label === undefined || c.status_label === null ? "Currently" : String(c.status_label);
    return this._iceItems()
      .map((it) => {
        const st = this._hass.states[it.switch];
        const name = this._name(it.cfg.name, it.switch, st?.attributes?.friendly_name || it.switch);
        const icon = it.cfg.icon || st?.attributes?.icon || "mdi:cube-outline";
        const value = it.status ? esc(this._format(it.status)) : "";
        const sub = it.status
          ? `<div class="sub s"${this._more(it.status)}>${label ? `${esc(label)}: ` : ""}${value}</div>`
          : "";
        return this._toggle(it.switch, name, icon, sub);
      })
      .join("");
  }

  _r_quiet_hours() {
    const sw = this._item("quiet_hours", "switch");
    if (!sw) return "";
    const start = this._item("quiet_hours", "start");
    const end = this._item("quiet_hours", "end");
    const sub =
      start && end
        ? `<div class="sub s"${this._more(start.id)}>${esc(this._format(start.id))} to ${esc(this._format(end.id))}</div>`
        : "";
    return this._toggle(sw.id, this._label(sw), this._icon(sw), sub);
  }

  _toggleGrid(group) {
    const cells = [];
    for (const key of Object.keys(CATALOG[group])) {
      const it = this._item(group, key);
      if (it) cells.push(this._toggle(it.id, this._label(it), this._icon(it)));
    }
    return cells.length ? `<div class="grid2">${cells.join("")}</div>` : "";
  }

  _r_cooling() {
    return this._toggleGrid("cooling");
  }

  _r_features() {
    return this._toggleGrid("features");
  }

  _valueGrid(group) {
    const cells = [];
    for (const key of Object.keys(CATALOG[group])) {
      const it = this._item(group, key);
      if (!it) continue;
      const st = this._hass.states[it.id];
      let cls = "";
      if (it.def.door && st && st.state !== "unavailable" && st.state !== "unknown") cls = st.state === "on" ? "open" : "closed";
      if (it.def.warn === "on" && st?.state === "on") cls = "warn";
      if (it.def.warn === "code" && st && !["none", "unavailable", "unknown"].includes(st.state)) cls = "warn";
      cells.push(
        `<div class="vc"${this._more(it.id)}><span class="s lbl">${this._iconHtml(this._icon(it))}${esc(this._label(it))}</span><span class="${cls}">${esc(this._format(it.id))}</span></div>`
      );
    }
    return cells.length ? `<div class="grid2">${cells.join("")}</div>` : "";
  }

  _r_flex_zone() {
    return this._valueGrid("flex_zone");
  }

  _r_setpoints() {
    return this._valueGrid("setpoints");
  }

  _r_sound() {
    return this._valueGrid("sound");
  }

  _r_alerts() {
    return this._valueGrid("alerts");
  }

  static getConfigElement() {
    return document.createElement("fridge-status-card-editor");
  }

  static getStubConfig(hass) {
    const found = Object.keys(hass?.states || {}).find((id) => id.startsWith("sensor.") && id.endsWith("_fridge_temperature"));
    return found ? { prefix: found.slice("sensor.".length, -"_fridge_temperature".length) } : { prefix: "" };
  }
}

// ---- visual editor: one tab per group ----
const EDITOR_LABELS = {
  prefix: "Entity prefix",
  background: "Card background",
  disable_tap_actions: "Disable tap actions",
  _show: "Show this group",
  align: "Text alignment",
  open_text: "Door open text",
  closed_text: "Door closed text",
  status_label: "Status label",
  show: "Show",
  show_door: "Show the door line",
  entity: "Entity",
  door: "Door sensor",
  name: "Name",
  icon: "Icon",
  switch: "Switch",
  status: "Status sensor",
};

const EDITOR_HELP = {
  prefix: "The shared start of the entity ids, for example kitchen_refrigerator. Entities are found from it; set an entity below to use a different one.",
  background: "Off removes the card's background and blur, for use inside another panel.",
  disable_tap_actions: "Nothing in the card can be tapped, including the switches.",
  entity: "Leave empty to use the entity found from the prefix.",
  status_label: "Text before the making status, for example Currently.",
};

function clean(value) {
  if (Array.isArray(value)) return value.map(clean);
  if (value && typeof value === "object") {
    const out = {};
    for (const [k, v] of Object.entries(value)) {
      const c = clean(v);
      if (c === undefined || c === "" || (c && typeof c === "object" && !Array.isArray(c) && Object.keys(c).length === 0)) continue;
      out[k] = c;
    }
    return out;
  }
  return value;
}

// Home Assistant's form throws when a named expandable section has no data,
// so every one gets an object, empty when the item is not set.
function withSections(schema, data) {
  const out = { ...data };
  for (const item of schema) {
    if (item.type === "expandable" && item.name && (!out[item.name] || typeof out[item.name] !== "object")) {
      out[item.name] = {};
    }
  }
  return out;
}

function itemFields(domain, extra = []) {
  return [
    { name: "show", selector: { boolean: {} } },
    { name: "entity", selector: { entity: { domain } } },
    ...extra,
    { name: "name", selector: { entity_name: {} }, context: { entity: "entity" } },
    { name: "icon", selector: { icon: {} } },
  ];
}

function groupSchema(group) {
  const showField = { name: "_show", selector: { boolean: {} } };
  if (group === "compartments") {
    const tile = (key, title) => ({
      type: "expandable",
      name: key,
      title,
      schema: [
        ...itemFields("sensor", [
          { name: "show_door", selector: { boolean: {} } },
          { name: "door", selector: { entity: { domain: "binary_sensor" } } },
        ]),
        { name: "align", selector: { select: { mode: "dropdown", options: ALIGNS.map((v) => ({ value: v, label: v })) } } },
      ],
    });
    return [
      showField,
      { name: "align", selector: { select: { mode: "dropdown", options: ALIGNS.map((v) => ({ value: v, label: v })) } } },
      { name: "open_text", selector: { text: {} } },
      { name: "closed_text", selector: { text: {} } },
      tile("fridge", "Refrigerator"),
      tile("freezer", "Freezer"),
    ];
  }
  if (group === "ice") return [showField, { name: "status_label", selector: { text: {} } }];
  const items = Object.entries(CATALOG[group]).map(([key, def]) => ({
    type: "expandable",
    name: key,
    title: def.name,
    schema: itemFields(def.d),
  }));
  return [showField, ...items];
}

class FridgeStatusCardEditor extends HTMLElement {
  constructor() {
    super();
    this._tab = "general";
    this._built = false;
  }

  setConfig(config) {
    this._config = config || {};
    if (!this._built) this._build();
    this._refresh();
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._built) return;
    for (const f of this._allForms()) f.hass = hass;
  }

  _allForms() {
    return [...this.querySelectorAll("ha-form")];
  }

  _showList() {
    const s = this._config.show;
    if (s === undefined || s === null) return DEFAULT_SHOW;
    return Array.isArray(s) ? s : [s];
  }

  _build() {
    this._built = true;
    this.innerHTML = `
      <style>
        fridge-status-card-editor .tabs { display: flex; border-bottom: 1px solid var(--divider-color); margin-bottom: 16px; overflow-x: auto; }
        fridge-status-card-editor .tab { appearance: none; background: none; border: 0; border-bottom: 2px solid transparent; color: var(--secondary-text-color); font: inherit; font-weight: 500; padding: 10px 14px; cursor: pointer; white-space: nowrap; }
        fridge-status-card-editor .tab.active { color: var(--primary-color); border-bottom-color: var(--primary-color); }
        fridge-status-card-editor .tab.on::after { content: " \\2022"; color: var(--primary-color); }
        fridge-status-card-editor ha-form { display: block; margin-bottom: 12px; }
        fridge-status-card-editor .help { color: var(--secondary-text-color); font-size: 12px; margin: 0 0 12px; }
        fridge-status-card-editor .actions { display: flex; gap: 8px; flex-wrap: wrap; margin: 8px 0; }
        fridge-status-card-editor .actions button { font: inherit; padding: 6px 12px; border-radius: 6px; border: 1px solid var(--divider-color); background: none; color: var(--primary-text-color); cursor: pointer; }
        fridge-status-card-editor [hidden] { display: none !important; }
      </style>
      <div class="tabs"></div>`;
    const tabs = this.querySelector(".tabs");
    const entries = [["general", "General"], ...GROUPS.map((g) => [g, GROUP_TITLES[g]])];
    this._forms = {};
    this._panes = {};
    for (const [id, title] of entries) {
      const btn = document.createElement("button");
      btn.className = "tab";
      btn.dataset.tab = id;
      btn.textContent = title;
      btn.addEventListener("click", () => {
        this._tab = id;
        this._showTab();
      });
      tabs.appendChild(btn);
      const pane = document.createElement("div");
      pane.className = "pane";
      pane.dataset.pane = id;
      const form = document.createElement("ha-form");
      form.computeLabel = (s) =>
        s.type === "expandable" && s.title
          ? s.title
          : EDITOR_LABELS[s.name] || String(s.name).replace(/_/g, " ").replace(/^\w/, (m) => m.toUpperCase());
      form.computeHelper = (s) => EDITOR_HELP[s.name];
      form.schema =
        id === "general"
          ? [
              { name: "prefix", selector: { text: {} } },
              { name: "background", selector: { boolean: {} } },
              { name: "disable_tap_actions", selector: { boolean: {} } },
            ]
          : groupSchema(id);
      form.addEventListener("value-changed", (ev) => (id === "general" ? this._generalChanged(ev) : this._groupChanged(id, ev)));
      pane.appendChild(form);
      this._forms[id] = form;
      if (id === "ice") {
        const list = document.createElement("div");
        list.className = "icelist";
        pane.appendChild(list);
        this._iceList = list;
      }
      this.appendChild(pane);
      this._panes[id] = pane;
    }
    this._showTab();
  }

  _showTab() {
    for (const t of this.querySelectorAll(".tab")) t.classList.toggle("active", t.dataset.tab === this._tab);
    for (const [id, pane] of Object.entries(this._panes)) pane.hidden = id !== this._tab;
  }

  _normalised(group) {
    const raw = groupConfig(this._config, group);
    const data = {};
    for (const [k, v] of Object.entries(raw)) {
      data[k] = CATALOG[group] && CATALOG[group][k] ? asItem(v) : v;
    }
    return data;
  }

  _refresh() {
    const shown = this._showList();
    this._forms.general.hass = this._hass;
    this._forms.general.data = {
      prefix: this._config.prefix || "",
      background: this._config.background !== false,
      disable_tap_actions: this._config.disable_tap_actions === true,
    };
    for (const g of GROUPS) {
      const form = this._forms[g];
      form.hass = this._hass;
      const data = g === "ice" ? { status_label: groupConfig(this._config, "ice").status_label ?? "" } : this._normalised(g);
      const filled = withSections(form.schema, { ...data, _show: shown.includes(g) });
      for (const key of Object.keys(CATALOG[g] || {})) {
        filled[key] = { ...filled[key], show: filled[key].show !== false };
        if (g === "compartments") filled[key].show_door = filled[key].show_door !== false;
      }
      form.data = filled;
      this.querySelector(`.tab[data-tab="${g}"]`).classList.toggle("on", shown.includes(g));
    }
    if (this._iceList) this._renderIce();
  }

  _emit(config) {
    if (JSON.stringify(config) === JSON.stringify(this._config)) return;
    this._config = config;
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config }, bubbles: true, composed: true }));
    this._refresh();
  }

  _generalChanged(ev) {
    ev.stopPropagation();
    const v = ev.detail.value || {};
    const config = { ...this._config };
    const prefix = typeof v.prefix === "string" ? v.prefix.trim() : "";
    if (prefix) config.prefix = prefix;
    else delete config.prefix;
    if (v.background === false) config.background = false;
    else delete config.background;
    if (v.disable_tap_actions === true) config.disable_tap_actions = true;
    else delete config.disable_tap_actions;
    this._emit(config);
  }

  _groupChanged(group, ev) {
    ev.stopPropagation();
    const { _show, ...rest } = ev.detail.value || {};
    const config = { ...this._config };
    const list = this._showList();
    if (_show !== undefined && _show !== list.includes(group)) {
      config.show = _show ? [...list, group] : list.filter((x) => x !== group);
    }
    if (group === "ice") {
      const next = { ...groupConfig(this._config, "ice") };
      if (typeof rest.status_label === "string" && rest.status_label !== "") next.status_label = rest.status_label;
      else delete next.status_label;
      if (Object.keys(next).length) config.ice = next;
      else delete config.ice;
    } else {
      for (const key of Object.keys(CATALOG[group])) {
        if (rest[key]) {
          rest[key] = { ...rest[key] };
          if (rest[key].show === true) delete rest[key].show;
          if (rest[key].show_door === true) delete rest[key].show_door;
        }
      }
      const cleaned = clean(rest);
      if (Object.keys(cleaned).length) config[group] = cleaned;
      else delete config[group];
    }
    this._emit(config);
  }

  // ---- ice makers: a list of switch and status pairs ----
  _iceItemsConfig() {
    const c = groupConfig(this._config, "ice");
    return Array.isArray(c.items) ? c.items.map(asItem) : null;
  }

  _setIceItems(items) {
    const current = groupConfig(this._config, "ice");
    const next = clean({ ...current, items });
    const config = { ...this._config };
    if (items === null) delete next.items;
    if (Object.keys(next).length) config.ice = next;
    else delete config.ice;
    this._emit(config);
  }

  _renderIce() {
    const list = this._iceList;
    list.innerHTML = "";
    const items = this._iceItemsConfig();
    const help = document.createElement("p");
    help.className = "help";
    help.textContent = items
      ? "Ice makers listed here replace the ones found from the prefix."
      : "Ice makers are found from the prefix. List them here to change their entities, names or icons.";
    list.appendChild(help);
    (items || []).forEach((item, i) => {
      const form = document.createElement("ha-form");
      form.hass = this._hass;
      form.computeLabel = (s) => EDITOR_LABELS[s.name] || s.name;
      form.schema = [
        { name: "show", selector: { boolean: {} } },
        { name: "switch", selector: { entity: { domain: "switch" } } },
        { name: "status", selector: { entity: { domain: "sensor" } } },
        { name: "name", selector: { entity_name: {} }, context: { entity: "switch" } },
        { name: "icon", selector: { icon: {} } },
      ];
      form.data = { ...item, show: item.show !== false };
      form.addEventListener("value-changed", (ev) => {
        ev.stopPropagation();
        const next = items.slice();
        const value = { ...ev.detail.value };
        if (value.show === true) delete value.show;
        next[i] = value;
        this._setIceItems(next);
      });
      list.appendChild(form);
      const remove = document.createElement("button");
      remove.textContent = "Remove this ice maker";
      remove.addEventListener("click", () => this._setIceItems(items.filter((_, j) => j !== i)));
      const row = document.createElement("div");
      row.className = "actions";
      row.appendChild(remove);
      list.appendChild(row);
    });
    const actions = document.createElement("div");
    actions.className = "actions";
    const add = document.createElement("button");
    add.textContent = "Add an ice maker";
    add.addEventListener("click", () => this._setIceItems([...(items || []), { switch: "", status: "" }]));
    actions.appendChild(add);
    if (items) {
      const back = document.createElement("button");
      back.textContent = "Find them from the prefix again";
      back.addEventListener("click", () => this._setIceItems(null));
      actions.appendChild(back);
    }
    list.appendChild(actions);
  }
}

if (!customElements.get("fridge-status-card")) {
  customElements.define("fridge-status-card", FridgeStatusCard);
}
if (!customElements.get("fridge-status-card-editor")) {
  customElements.define("fridge-status-card-editor", FridgeStatusCardEditor);
}

window.customCards = window.customCards || [];
window.customCards.push({
  type: "fridge-status-card",
  name: "Fridge Status Card",
  description: "A refrigerator in one card: temperatures and doors, the water filter, the ice makers and optional settings, found from one entity prefix.",
  preview: true,
});
