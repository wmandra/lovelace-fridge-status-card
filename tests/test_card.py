"""Browser tests for fridge-status-card (stubbed hass, headless Chromium).

Run: python tests/test_card.py   (needs `pip install playwright` and
`playwright install chromium`).
"""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

JS = (Path(__file__).resolve().parent.parent / "lovelace-fridge-status-card.js").read_text()

EVALUATE = """async()=>{
  const S=(s,a={})=>({state:String(s),attributes:a});
  const P='kitchen_refrigerator';
  const base={
    ['sensor.'+P+'_fridge_temperature']:S(37,{friendly_name:'Refrigerator Fridge temperature',unit_of_measurement:'\\u00b0F',device_class:'temperature'}),
    ['sensor.'+P+'_freezer_temperature']:S(0,{friendly_name:'Refrigerator Freezer temperature',unit_of_measurement:'\\u00b0F',device_class:'temperature'}),
    ['binary_sensor.'+P+'_fridge_door_open']:S('off',{friendly_name:'Refrigerator Fridge door open',device_class:'door'}),
    ['binary_sensor.'+P+'_freezer_door_open']:S('off',{friendly_name:'Refrigerator Freezer door open',device_class:'door'}),
    ['binary_sensor.'+P+'_flex_zone_door_open']:S('off',{friendly_name:'Refrigerator Flex zone door open',device_class:'door'}),
    ['select.'+P+'_flex_zone_mode']:S('cv_ttype_rf9000a_freeze',{friendly_name:'Refrigerator Flex zone mode'}),
    ['number.'+P+'_fridge_setpoint']:S(37,{unit_of_measurement:'\\u00b0F'}),
    ['number.'+P+'_freezer_setpoint']:S(0,{unit_of_measurement:'\\u00b0F'}),
    ['sensor.'+P+'_filter_usage']:S(38,{friendly_name:'Refrigerator Filter usage'}),
    ['sensor.'+P+'_filter_status']:S('normal',{device_class:'enum'}),
    ['button.'+P+'_reset_water_filter']:S('unknown',{friendly_name:'Refrigerator Reset water filter'}),
    ['switch.'+P+'_cubed_ice_enabled']:S('on',{friendly_name:'Cubed Ice'}),
    ['sensor.'+P+'_cubed_ice_making_status']:S('icestatus_stop',{device_class:'enum'}),
    ['switch.'+P+'_ice_bites_enabled']:S('off',{friendly_name:'Ice Bites'}),
    ['sensor.'+P+'_ice_bites_making_status']:S('icestatus_making',{device_class:'enum'}),
    ['switch.'+P+'_nighttime_ice_quiet_mode']:S('off',{friendly_name:'Refrigerator Nighttime ice quiet mode'}),
    ['time.'+P+'_nighttime_ice_quiet_mode_start']:S('23:30:00'),
    ['time.'+P+'_nighttime_ice_quiet_mode_end']:S('06:00:00'),
    ['switch.'+P+'_rapid_fridge']:S('off'),['switch.'+P+'_rapid_freezing']:S('off'),['switch.'+P+'_ai_energy_mode']:S('on'),['switch.'+P+'_defrost_delay']:S('off'),
    ['switch.'+P+'_auto_door_opener']:S('on'),['switch.'+P+'_autofill_pitcher']:S('on'),['switch.'+P+'_brighten_gradually']:S('off'),
    ['select.'+P+'_sound_mode']:S('voice'),['number.'+P+'_sound_volume']:S(6),['sensor.'+P+'_sound_output']:S('speaker'),['binary_sensor.'+P+'_alarm_in_mute']:S('off'),
    ['sensor.'+P+'_alarm_code']:S('none',{device_class:'enum'}),['binary_sensor.'+P+'_defrost_active']:S('off'),['binary_sensor.'+P+'_firmware_update_available']:S('off',{device_class:'update'}),
    'sensor.other_fridge_temperature':S(41,{unit_of_measurement:'\\u00b0F'}),
  };
  const words={icestatus_stop:'Stopped',icestatus_making:'Making',normal:'Normal',cv_ttype_rf9000a_freeze:'Freezer',none:'None'};
  const fmt=(x)=>{const s=x.state;const dc=x.attributes.device_class;
    if(dc==='door')return s==='on'?'Open':'Closed';
    if(dc==='update')return s==='on'?'Update available':'Up to date';
    if(s==='on')return 'On'; if(s==='off')return 'Off';
    if(words[s])return words[s];
    const u=x.attributes.unit_of_measurement;return u?s+' '+u:s};
  const reg={entities:{['sensor.'+P+'_fridge_temperature']:{device_id:'d1',name:'Fridge temperature'}},devices:{d1:{name:'Refrigerator',area_id:'kitchen'}},areas:{kitchen:{name:'Kitchen',floor_id:'f1'}},floors:{f1:{name:'Main floor'}}};
  const calls=[];
  const hassOf=(st=base)=>({states:st,formatEntityState:fmt,callService:(...a)=>calls.push(a),...reg});
  const mk=(cfg,st=base)=>{const e=document.createElement('fridge-status-card');document.body.appendChild(e);e.setConfig(cfg);e.hass=hassOf(st);return e};
  const q=(e,s)=>e.shadowRoot.querySelector(s);
  const qa=(e,s)=>[...e.shadowRoot.querySelectorAll(s)];
  const txt=(e,s)=>q(e,s)?.textContent.trim();
  const out={};
  window.confirm=()=>true;

  // defaults: compartments, filter, ice, from the prefix
  let e=mk({prefix:P});
  out.groups=qa(e,'.sec').map(x=>x.dataset.g);
  out.tiles=qa(e,'.tile').map(t=>({name:t.querySelector('.thead span').textContent,icon:t.querySelector('ha-icon').getAttribute('icon'),temp:t.querySelector('.temp').textContent,door:t.querySelector('.door').textContent,cls:t.querySelector('.door').className,align:t.className}));
  out.filter={label:txt(e,'.lbl.s'),value:txt(e,'.fv'),bar:q(e,'.bar i').style.width,status:txt(e,'.sec[data-g=filter] .row:last-child .s'),btn:txt(e,'.btn')};
  out.ice=qa(e,'[data-g=ice] .row').map(r=>({name:r.querySelector('.lbl').textContent.trim(),icon:r.querySelector('ha-icon').getAttribute('icon'),on:r.querySelector('.sw').classList.contains('on'),checked:r.querySelector('.sw').getAttribute('aria-checked')}));
  out.ice_sub=qa(e,'[data-g=ice] .sub').map(x=>x.textContent);

  out.bar_clamp=[150,-5,'unavailable'].map(v=>{const x=mk({prefix:P,show:['filter']},{...base,['sensor.'+P+'_filter_usage']:S(v)});return [q(x,'.bar i').style.width,txt(x,'.fv')]});
  out.bar_clamp=[150,-5,'unavailable'].map(v=>{const x=mk({prefix:P,show:['filter']},{...base,['sensor.'+P+'_filter_usage']:S(v)});return [q(x,'.bar i').style.width,txt(x,'.fv')]});

  // actions
  const mi=[]; e.addEventListener('hass-more-info',x=>mi.push(x.detail.entityId));
  q(e,'.tile .temp').click(); q(e,'.tile .door').click(); q(e,'.tile .thead').click(); q(e,'.fv').click();
  q(e,'.tile .door').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));
  q(e,'.tile .door').dispatchEvent(new KeyboardEvent('keydown',{key:'x',bubbles:true}));
  out.more_info=mi;
  calls.length=0;
  q(e,'[data-toggle]').click();
  out.toggle=calls.slice();
  calls.length=0; q(e,'.btn').click(); out.press=calls.slice();
  calls.length=0; window.confirm=()=>false; q(e,'.btn').click(); out.press_declined=calls.length; window.confirm=()=>true;
  calls.length=0; q(e,'[data-toggle]').dispatchEvent(new KeyboardEvent('keydown',{key:' ',bubbles:true})); out.toggle_key=calls.length;

  // door open
  const open={...base,['binary_sensor.'+P+'_fridge_door_open']:S('on')};
  e=mk({prefix:P},open); out.door_open=[txt(e,'.tile .door'),q(e,'.tile .door').className];
  e=mk({prefix:P,compartments:{open_text:'Open!',closed_text:'Shut',open_color:'red',closed_color:'#00ff00'}},open);
  out.door_text=qa(e,'.door').map(d=>[d.textContent,d.style.color]);
  const gone={...base,['binary_sensor.'+P+'_fridge_door_open']:S('unavailable')};
  e=mk({prefix:P},gone); out.door_unavailable=[txt(e,'.tile .door'),q(e,'.tile .door').className];

  // alignment
  out.align=['left','center','right'].map(a=>qa(mk({prefix:P,compartments:{align:a}}),'.tile').map(t=>t.className));
  out.align_tile=qa(mk({prefix:P,compartments:{align:'center',freezer:{align:'right'}}}),'.tile').map(t=>t.className);
  out.align_geo=['left','center','right'].map(a=>{const x=mk({prefix:P,compartments:{align:a}});const t=q(x,'.tile').getBoundingClientRect();const h=q(x,'.thead').getBoundingClientRect();const v=q(x,'.temp').getBoundingClientRect();return [Math.round(h.left-t.left),Math.round(t.right-h.right),Math.round(t.right-v.right),getComputedStyle(q(x,'.tile')).textAlign]});

  // show: order and selection
  out.show_order=qa(mk({prefix:P,show:['ice','compartments']}),'.sec').map(x=>x.dataset.g);
  out.show_string=qa(mk({prefix:P,show:'cooling'}),'.sec').map(x=>x.dataset.g);
  out.show_all=qa(mk({prefix:P,show:['compartments','flex_zone','setpoints','filter','ice','quiet_hours','cooling','features','sound','alerts']}),'.sec').map(x=>x.dataset.g);

  // the other groups
  const grp=(g,cfg={})=>mk({prefix:P,show:[g],...cfg});
  const cell=(c)=>[...c.children].map(x=>x.textContent.trim()).join(' ');
  out.setpoints=qa(grp('setpoints'),'.vc').map(cell);
  out.flex=qa(grp('flex_zone'),'.vc').map(c=>[cell(c),c.lastElementChild.className]);
  out.quiet=(()=>{const x=grp('quiet_hours');return [txt(x,'.lbl'),txt(x,'.sub'),x.shadowRoot.querySelector('.sw').classList.contains('on'),q(x,'ha-icon').getAttribute('icon')]})();
  out.cooling=qa(grp('cooling'),'.row').map(r=>[r.querySelector('.lbl').textContent.trim(),r.querySelector('.sw').classList.contains('on')]);
  out.features=qa(grp('features'),'.row').map(r=>r.querySelector('.lbl').textContent.trim());
  out.sound=qa(grp('sound'),'.vc').map(cell);
  out.alerts_clear=qa(grp('alerts'),'.vc').map(c=>[cell(c),c.lastElementChild.className]);
  const bad={...base,['binary_sensor.'+P+'_defrost_active']:S('on'),['sensor.'+P+'_alarm_code']:S('door_open'),['binary_sensor.'+P+'_firmware_update_available']:S('on',{device_class:'update'})};
  out.alerts_active=qa(mk({prefix:P,show:['alerts']},bad),'.vc').map(c=>c.lastElementChild.className);

  // explicit entities, no prefix, missing entities
  e=mk({show:['compartments'],compartments:{fridge:{entity:'sensor.other_fridge_temperature'}}});
  out.explicit_no_prefix=qa(e,'.tile').map(t=>[t.querySelector('.thead span').textContent,t.querySelector('.temp').textContent,!!t.querySelector('.door')]);
  e=mk({prefix:P,compartments:{fridge:{entity:'sensor.other_fridge_temperature',door:'binary_sensor.'+P+'_freezer_door_open'}}});
  out.explicit_over_derived=[txt(e,'.tile .temp'),qa(e,'.tile .door').length];
  e=mk({prefix:'nothing_here'}); out.no_match=txt(e,'.empty');
  e=mk({}); out.no_prefix=txt(e,'.empty');
  e=mk({prefix:P+'_',show:['setpoints']}); out.prefix_underscore=qa(e,'.vc').length;
  const missing={...base}; delete missing['sensor.'+P+'_freezer_temperature'];
  out.derived_missing=qa(mk({prefix:P},missing),'.tile').length;
  e=mk({show:['compartments'],compartments:{freezer:'sensor.nowhere'}}); out.explicit_missing=[qa(e,'.tile').length,txt(e,'.temp')];

  // names and icons
  e=mk({prefix:P,compartments:{fridge:{name:'Kitchen fridge',icon:'mdi:food'},freezer:{name:'Deep freeze'}}});
  out.names=qa(e,'.tile').map(t=>[t.querySelector('.thead span').textContent,t.querySelector('ha-icon').getAttribute('icon')]);
  out.name_parts=txt(mk({prefix:P,compartments:{fridge:{name:[{type:'area'},{type:'device'},{type:'entity'},{type:'text',text:'Temp'}]}}}),'.thead span');
  out.name_object=txt(mk({prefix:P,compartments:{fridge:{name:{type:'area'}}}}),'.thead span');
  out.name_empty_parts=txt(mk({prefix:P,compartments:{fridge:{name:[{type:'floor'}]}}}),'.thead span');
  out.name_floor=txt(mk({prefix:P,compartments:{fridge:{name:[{type:'floor'},{type:'text',text:'x'}]}}}),'.thead span');
  e=mk({prefix:P,show:['cooling','filter','ice'],cooling:{rapid_fridge:{name:'Fast fridge',icon:'mdi:flash'}},filter:{usage:{name:'Water filter',icon:'mdi:water'}},ice:{items:[{switch:'switch.'+P+'_cubed_ice_enabled',status:'sensor.'+P+'_cubed_ice_making_status',name:'Cubes',icon:'mdi:cube'}]}});
  out.overrides=[txt(e,'[data-g=cooling] .lbl'),q(e,'[data-g=cooling] ha-icon').getAttribute('icon'),txt(e,'.lbl.s'),qa(e,'[data-g=ice] .row').map(r=>[r.querySelector('.lbl').textContent.trim(),r.querySelector('ha-icon').getAttribute('icon')])];
  e=mk({prefix:P,compartments:{fridge:{name:'<b>x</b> & "q"'}}}); out.escaped=[txt(e,'.thead span'),!!q(e,'.thead b')];
  out.string_item=cell(q(mk({show:['setpoints'],setpoints:{fridge:'number.'+P+'_fridge_setpoint'}}),'.vc'));

  // ice
  out.ice_label=['Now',''].map(l=>qa(mk({prefix:P,ice:{status_label:l}}),'[data-g=ice] .sub').map(x=>x.textContent));
  out.ice_array=qa(mk({prefix:P,ice:[{switch:'switch.'+P+'_ice_bites_enabled',status:'sensor.'+P+'_ice_bites_making_status'}]}),'[data-g=ice] .row').length;
  out.ice_no_status=qa(mk({prefix:P,ice:{items:[{switch:'switch.'+P+'_ice_bites_enabled'}]}}),'[data-g=ice] .sub').length;
  out.ice_empty_list=qa(mk({prefix:P,ice:{items:[]}}),'[data-g=ice] .row').length;
  out.ice_unrelated=(()=>{const st={...base,['switch.'+P+'_cooler_enabled']:S('on')};return qa(mk({prefix:P},st),'[data-g=ice] .row').length})();

  // hiding items
  out.hide_reset=[qa(mk({prefix:P,show:['filter'],filter:{reset:{show:false}}}),'.btn').length,qa(mk({prefix:P,show:['filter']}),'.btn').length];
  out.hide_reset_row=(()=>{const x=mk({prefix:P,show:['filter'],filter:{status:{show:false},reset:{show:false}}});return [qa(x,'.row').length,qa(x,'.bar').length]})();
  out.hide_cooling=qa(mk({prefix:P,show:['cooling'],cooling:{rapid_fridge:{show:false},defrost_delay:{show:false}}}),'.row .lbl').map(x=>x.textContent.trim());
  out.hide_all_items=qa(mk({prefix:P,show:['setpoints'],setpoints:{fridge:{show:false},freezer:{show:false}}}),'.sec').length;
  out.hide_tile=qa(mk({prefix:P,compartments:{freezer:{show:false}}}),'.tile').map(t=>t.querySelector('.thead span').textContent);
  out.hide_door=qa(mk({prefix:P,compartments:{fridge:{show_door:false}}}),'.tile').map(t=>!!t.querySelector('.door'));
  out.show_true=qa(mk({prefix:P,show:['setpoints'],setpoints:{fridge:{show:true}}}),'.vc').length;
  out.hide_ice=qa(mk({prefix:P,ice:{items:[{switch:'switch.'+P+'_cubed_ice_enabled',status:'sensor.'+P+'_cubed_ice_making_status',show:false},{switch:'switch.'+P+'_ice_bites_enabled',status:'sensor.'+P+'_ice_bites_making_status'}]}}),'[data-g=ice] .lbl').map(x=>x.textContent.trim());
  out.hide_not_collected=(()=>{const x=mk({prefix:P,show:['cooling'],cooling:{rapid_fridge:{show:false}}});return x._collect().length})();

  // taps off, background
  e=mk({prefix:P,show:['compartments','filter','ice'],disable_tap_actions:true});
  out.taps_off={more:qa(e,'[data-more]').length,toggles:qa(e,'[data-toggle]').length,press:qa(e,'[data-press]').length,btn_disabled:q(e,'.btn').disabled,aria:qa(e,'.sw').map(s=>s.getAttribute('aria-disabled'))};
  const mi2=[]; e.addEventListener('hass-more-info',x=>mi2.push(1)); calls.length=0; q(e,'.temp').click(); q(e,'.sw').click(); out.taps_off.fired=[mi2.length,calls.length];
  out.background=[mk({prefix:P}),mk({prefix:P,background:false}),mk({prefix:P,background:true})].map(x=>q(x,'ha-card').classList.contains('nobg'));
  out.unavailable_switch=(()=>{const st={...base,['switch.'+P+'_cubed_ice_enabled']:S('unavailable')};const x=mk({prefix:P},st);calls.length=0;const sw=q(x,'.sw');sw.click();return [sw.getAttribute('aria-disabled'),calls.length,sw.className]})();

  // updates
  e=mk({prefix:P}); let n=0; const orig=e._update.bind(e); e._update=()=>{n++;orig()};
  e.hass=hassOf({...base,'light.other':S('on')}); out.unrelated=n;
  e.hass=hassOf({...base,['sensor.'+P+'_fridge_temperature']:S(40,{unit_of_measurement:'\\u00b0F'})}); out.related=[n,txt(e,'.tile .temp')];
  e.hass=hassOf({...base,['sensor.'+P+'_fridge_temperature']:S(40,{unit_of_measurement:'\\u00b0F'}),['switch.'+P+'_ice_bites_enabled']:S('on',{friendly_name:'Ice Bites'})}); out.ice_switch=[n,qa(e,'[data-g=ice] .sw').map(s=>s.classList.contains('on'))];
  const added={...base,['switch.'+P+'_crushed_enabled']:S('on',{friendly_name:'Crushed'}),['sensor.'+P+'_crushed_making_status']:S('none')};
  e.hass=hassOf(added); out.ice_found_later=qa(e,'[data-g=ice] .row').length;

  // css variables and defaults
  const css=mk({prefix:P}).shadowRoot.querySelector('style').textContent;
  out.css=['--fridge-status-card-state-size, 30px','--fridge-status-card-name-size, 15px','--fridge-status-card-status-size, 14px','--fridge-status-card-closed-color, var(--success-color)','--fridge-status-card-open-color, var(--error-color)','--fridge-status-card-toggle-color, var(--primary-color)','--fridge-status-card-secondary-text-color, var(--secondary-text-color)','--fridge-status-card-bar-background, var(--ha-color-fill-neutral-normal-resting','--fridge-status-card-padding'].map(s=>css.includes(s));

  // errors
  const bad2=(cfg)=>{try{document.createElement('fridge-status-card').setConfig(cfg);return 'no error'}catch(er){return er.message}};
  out.errors=[bad2(null),bad2({prefix:3}),bad2({show:['nope']}),bad2({compartments:{align:'up'}}),bad2({compartments:{fridge:{align:'up'}}}),bad2({prefix:P})];
  out.sizes=[mk({prefix:P}).getCardSize(),mk({prefix:P}).getGridOptions()];
  out.stub=[customElements.get('fridge-status-card').getStubConfig({states:base}),customElements.get('fridge-status-card').getStubConfig({states:{}})];
  out.registered=window.customCards.some(c=>c.type==='fridge-status-card');
  out.preview=(window.customCards.find(c=>c.type==='fridge-status-card')||{}).preview;

  // editor
  const HForm=class extends HTMLElement{};
  if(!customElements.get('ha-form'))customElements.define('ha-form',HForm);
  const mkEd=(cfg)=>{const ed=document.createElement('fridge-status-card-editor');document.body.appendChild(ed);const got=[];ed.addEventListener('config-changed',v=>got.push(v.detail.config));ed.hass={};ed.setConfig(cfg);return {ed,got,form:(id)=>ed.querySelector('[data-pane='+id+'] ha-form')}};
  const names=(sch)=>sch.flatMap(i=>i.schema?[i.name,...names(i.schema)]:[i.name]);
  const change=(ed,id,value)=>{const f=ed.querySelector('[data-pane='+id+'] ha-form');f.dispatchEvent(new CustomEvent('value-changed',{detail:{value}}))};
  let m=mkEd({prefix:P});
  out.ed_registered=typeof customElements.get('fridge-status-card').getConfigElement==='function'&&!!customElements.get('fridge-status-card-editor');
  out.ed_tabs=[...m.ed.querySelectorAll('.tab')].map(t=>t.textContent);
  out.ed_on=[...m.ed.querySelectorAll('.tab.on')].map(t=>t.dataset.tab);
  out.ed_general=m.form('general').data;
  out.ed_general_schema=names(m.form('general').schema);
  out.ed_comp_schema=names(m.form('compartments').schema);
  out.ed_schemas=Object.fromEntries(['flex_zone','setpoints','filter','ice','quiet_hours','cooling','features','sound','alerts'].map(g=>[g,names(m.form(g).schema).filter(x=>!['entity','name','icon','show'].includes(x))]));
  out.ed_item_fields=names(m.form('cooling').schema.find(s=>s.name==='rapid_fridge').schema);
  out.ed_name_selector=m.form('cooling').schema.find(s=>s.name==='rapid_fridge').schema.find(s=>s.name==='name');
  out.ed_show_data=['compartments','flex_zone'].map(g=>m.form(g).data._show);
  out.ed_sections=Object.fromEntries(['compartments','flex_zone','setpoints','filter','quiet_hours','cooling','features','sound','alerts'].map(g=>{const f=m.form(g);return [g,f.schema.filter(i=>i.type==='expandable').every(i=>f.data[i.name]&&typeof f.data[i.name]==='object')]}));
  out.ed_sections_set=(()=>{const x=mkEd({prefix:P,cooling:{rapid_fridge:'switch.q'}});return [x.form('cooling').data.rapid_fridge,x.form('cooling').data.defrost_delay]})();
  out.ed_labels=(()=>{const f=m.form('quiet_hours');const sw=f.schema.find(i=>i.name==='switch');const st=m.form('filter').schema.find(i=>i.name==='status');return [f.computeLabel(sw),f.computeLabel(sw.schema[1]),m.form('filter').computeLabel(st),m.form('cooling').computeLabel({name:'_show'}),m.form('general').computeLabel({name:'disable_tap_actions'})]})();
  change(m.ed,'general',{prefix:' my_fridge ',background:false,disable_tap_actions:true}); out.ed_general_change=m.got.at(-1);
  change(m.ed,'general',{prefix:'',background:true,disable_tap_actions:false}); out.ed_general_clear=m.got.at(-1);
  m=mkEd({prefix:P}); change(m.ed,'flex_zone',{_show:true}); out.ed_show_on=m.got.at(-1);
  m=mkEd({prefix:P}); change(m.ed,'compartments',{_show:false}); out.ed_show_off=m.got.at(-1).show;
  m=mkEd({prefix:P}); change(m.ed,'cooling',{_show:false,rapid_fridge:{entity:'switch.x',name:'Fast',icon:''}}); out.ed_item=m.got.at(-1);
  m=mkEd({prefix:P,sound:{mode:'select.x'}}); out.ed_string_item=m.form('sound').data.mode;
  change(m.ed,'sound',{_show:false,mode:{entity:''}}); out.ed_empty_removed=m.got.at(-1);
  m=mkEd({prefix:P,compartments:{align:'center',fridge:{name:'A'}}}); change(m.ed,'compartments',{_show:true,align:'center',fridge:{name:'A'}}); out.ed_no_change=m.got.length;
  m=mkEd({prefix:P,tap_action:1,compartments:{align:'center'}}); change(m.ed,'filter',{_show:false,usage:{name:'W'}}); out.ed_keeps=m.got.at(-1);
  m=mkEd({prefix:P,cooling:{rapid_fridge:{show:false}},compartments:{fridge:{show_door:false}}});
  out.ed_show_defaults=[m.form('cooling').data.rapid_fridge.show,m.form('cooling').data.defrost_delay.show,m.form('compartments').data.fridge.show_door,m.form('compartments').data.freezer.show_door,m.form('compartments').data.fridge.show];
  change(m.ed,'cooling',{_show:false,rapid_fridge:{show:true},defrost_delay:{show:false}}); out.ed_show_written=m.got.at(-1).cooling;
  change(m.ed,'compartments',{_show:true,fridge:{show:true,show_door:true},freezer:{show:false,show_door:false}}); out.ed_door_written=m.got.at(-1).compartments;
  m=mkEd({prefix:P,ice:{items:[{switch:'switch.a',show:false}]}}); out.ed_ice_show=m.ed.querySelector('.icelist ha-form').data;
  m.ed.querySelector('.icelist ha-form').dispatchEvent(new CustomEvent('value-changed',{detail:{value:{switch:'switch.a',show:true}}})); out.ed_ice_show_dropped=m.got.at(-1).ice.items;
  m.ed.querySelector('.icelist ha-form').dispatchEvent(new CustomEvent('value-changed',{detail:{value:{switch:'switch.a',show:false}}})); out.ed_ice_show_off=m.got.at(-1).ice.items;
  out.ed_ice_show_default=mkEd({prefix:P,ice:{items:[{switch:'switch.b'}]}}).ed.querySelector('.icelist ha-form').data;
  out.ed_ice_form_fields=m.ed.querySelector('.icelist ha-form').schema.map(i=>i.name);
  m=mkEd({prefix:P}); change(m.ed,'ice',{_show:true,status_label:'Now'}); out.ed_ice_label=m.got.at(-1);
  change(m.ed,'ice',{_show:true,status_label:''}); out.ed_ice_label_clear=m.got.at(-1);
  m=mkEd({prefix:P,ice:[{switch:'switch.a',status:'sensor.a'}]}); out.ed_ice_forms=m.ed.querySelectorAll('.icelist ha-form').length; change(m.ed,'ice',{_show:true,status_label:'Q'}); out.ed_ice_array_to_object=m.got.at(-1).ice;
  m=mkEd({prefix:P}); out.ed_ice_buttons0=[...m.ed.querySelectorAll('.icelist button')].map(b=>b.textContent);
  [...m.ed.querySelectorAll('.icelist button')].find(b=>b.textContent==='Add an ice maker').click(); out.ed_ice_add=m.got.at(-1).ice;
  out.ed_ice_buttons1=[...m.ed.querySelectorAll('.icelist button')].map(b=>b.textContent);
  m.ed.querySelector('.icelist ha-form').dispatchEvent(new CustomEvent('value-changed',{detail:{value:{switch:'switch.z',status:'sensor.z',name:'Z',icon:'mdi:z'}}})); out.ed_ice_edit=m.got.at(-1).ice;
  [...m.ed.querySelectorAll('.icelist button')].find(b=>b.textContent==='Find them from the prefix again').click(); out.ed_ice_reset=m.got.at(-1);
  m=mkEd({prefix:P,ice:{items:[{switch:'switch.a'},{switch:'switch.b'}]}}); [...m.ed.querySelectorAll('.icelist button')].find(b=>b.textContent==='Remove this ice maker').click(); out.ed_ice_remove=m.got.at(-1).ice.items.map(i=>i.switch);
  m=mkEd({prefix:P}); m.ed.querySelector('.tab[data-tab=ice]').click(); out.ed_tab=[...m.ed.querySelectorAll('.pane')].map(p=>[p.dataset.pane,p.hidden]).filter(x=>!x[1]).map(x=>x[0]);
  return out;
}"""


def check(name, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n   got  {got!r}\n   want {want!r}"))
    return ok


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.route("http://card.test/**", lambda r: r.fulfill(content_type="text/html", body="<html><body></body></html>"))
        await page.goto("http://card.test/")
        await page.add_script_tag(content=JS)
        o = await page.evaluate(EVALUATE)
        await b.close()

    results = []
    t = lambda *a: results.append(check(*a))
    t("default groups are compartments, filter, ice", o["groups"], ["compartments", "filter", "ice"])
    t(
        "tiles: name next to the icon, temperature, door line",
        o["tiles"],
        [
            {"name": "Refrigerator", "icon": "mdi:fridge", "temp": "37 °F", "door": "Door closed", "cls": "door closed", "align": "tile left"},
            {"name": "Freezer", "icon": "mdi:snowflake", "temp": "0 °F", "door": "Door closed", "cls": "door closed", "align": "tile left"},
        ],
    )
    t("filter bar is clamped to 0 to 100", o["bar_clamp"], [["100%", "150%"], ["0%", "-5%"], ["0%", "unavailable"]])
    t("filter: label, value with %, bar, status, button", o["filter"], {"label": "Filter usage", "value": "38%", "bar": "38%", "status": "Normal", "btn": "Reset filter"})
    t(
        "ice makers found from the prefix, named after their switch",
        o["ice"],
        [
            {"name": "Cubed Ice", "icon": "mdi:cube-outline", "on": True, "checked": "true"},
            {"name": "Ice Bites", "icon": "mdi:cube-outline", "on": False, "checked": "false"},
        ],
    )
    t("ice making status uses the translated state", o["ice_sub"], ["Currently: Stopped", "Currently: Making"])
    k = "kitchen_refrigerator"
    t(
        "more-info: temperature, door, name, filter, Enter; other keys ignored",
        o["more_info"],
        [f"sensor.{k}_fridge_temperature", f"binary_sensor.{k}_fridge_door_open", f"sensor.{k}_fridge_temperature", f"sensor.{k}_filter_usage", f"binary_sensor.{k}_fridge_door_open"],
    )
    t("toggle calls homeassistant.toggle", o["toggle"], [["homeassistant", "toggle", {"entity_id": f"switch.{k}_cubed_ice_enabled"}]])
    t("reset filter presses the button after a confirm", o["press"], [["button", "press", {"entity_id": f"button.{k}_reset_water_filter"}]])
    t("declined confirm does nothing", o["press_declined"], 0)
    t("Space on a switch toggles it", o["toggle_key"], 1)
    t("door open: text and color class", o["door_open"], ["Door open", "door open"])
    t("door texts and colors", o["door_text"], [["Open!", "var(--red-color)"], ["Shut", "rgb(0, 255, 0)"]])
    t("door unavailable shows the plain state", o["door_unavailable"], ["unavailable", "door s"])
    t("align option", o["align"], [["tile left", "tile left"], ["tile center", "tile center"], ["tile right", "tile right"]])
    t("per-tile align wins", o["align_tile"], ["tile center", "tile right"])
    left, center, right = o["align_geo"]
    t("align left: name and temperature start at the left edge", [left[0], left[3]], [0, "left"])
    t("align center: centered, equal space either side", [abs(center[0] - center[1]) <= 1, center[3]], [True, "center"])
    t("align right: name and temperature end at the right edge", [right[1], right[2], right[3]], [0, 0, "right"])
    t("show sets the order", o["show_order"], ["ice", "compartments"])
    t("show accepts one group as text", o["show_string"], ["cooling"])
    t("all ten groups", o["show_all"], ["compartments", "flex_zone", "setpoints", "filter", "ice", "quiet_hours", "cooling", "features", "sound", "alerts"])
    t("setpoints", o["setpoints"], ["Fridge setpoint 37 °F", "Freezer setpoint 0 °F"])
    t("flex zone: mode and door", o["flex"], [["Flex zone Freezer", ""], ["Flex zone door Closed", "closed"]])
    t("quiet hours: name, times, switch, icon", o["quiet"], ["Nighttime quiet mode", "23:30:00 to 06:00:00", False, "mdi:weather-night"])
    t("cooling modes", o["cooling"], [["Rapid fridge", False], ["Rapid freezing", False], ["AI energy mode", True], ["Defrost delay", False]])
    t("features", o["features"], ["Auto door opener", "Autofill pitcher", "Brighten gradually"])
    t("sound", o["sound"], ["Sound mode voice", "Volume 6", "Output speaker", "Alarm muted Off"])
    t("alerts when all is clear", o["alerts_clear"], [["Alarm None", ""], ["Defrosting Off", ""], ["Firmware update Up to date", ""]])
    t("alerts when something is active", o["alerts_active"], ["warn", "warn", "warn"])
    t("explicit entity without a prefix, no door", o["explicit_no_prefix"], [["Refrigerator", "41 °F", False]])
    t("explicit entities win over the prefix", o["explicit_over_derived"], ["41 °F", 2])
    t("a prefix that matches nothing", o["no_match"], "Nothing to show. Set prefix (for example kitchen_refrigerator) or list the entities.")
    t("no prefix and no entities", o["no_prefix"], "Nothing to show. Set prefix (for example kitchen_refrigerator) or list the entities.")
    t("a trailing underscore in the prefix is ignored", o["prefix_underscore"], 2)
    t("a derived entity that does not exist is left out", o["derived_missing"], 1)
    t("an explicit entity that does not exist is shown", o["explicit_missing"], [1, "—"])
    t("name and icon overrides", o["names"], [["Kitchen fridge", "mdi:food"], ["Deep freeze", "mdi:snowflake"]])
    t("composable name: area, device, entity and text parts", o["name_parts"], "Kitchen Refrigerator Fridge temperature Temp")
    t("a single name part as an object", o["name_object"], "Kitchen")
    t("a name with no parts falls back to the default", o["name_empty_parts"], "Main floor")
    t("floor part", o["name_floor"], "Main floor x")
    t("overrides in every group", o["overrides"], ["Fast fridge", "mdi:flash", "Water filter", [["Cubes", "mdi:cube"]]])
    t("names are escaped", o["escaped"], ['<b>x</b> & "q"', False])
    t("an item can be just an entity id", o["string_item"], "Fridge setpoint 37 °F")
    t("status label can be changed or removed", o["ice_label"], [["Now: Stopped", "Now: Making"], ["Stopped", "Making"]])
    t("ice can be a plain list", o["ice_array"], 1)
    t("an ice maker without a status has no second line", o["ice_no_status"], 0)
    t("an empty ice list shows none", o["ice_empty_list"], 0)
    t("an _enabled switch without a making status is not an ice maker", o["ice_unrelated"], 2)
    t("show: false hides the reset button, other items stay", o["hide_reset"], [0, 1])
    t("hiding the status and the reset leaves just the usage", o["hide_reset_row"], [1, 1])
    t("show: false hides single items in a group", o["hide_cooling"], ["Rapid freezing", "AI energy mode"])
    t("a group with every item hidden is not drawn", o["hide_all_items"], 0)
    t("show: false hides a tile", o["hide_tile"], ["Refrigerator"])
    t("show_door: false hides the door line of one tile", o["hide_door"], [False, True])
    t("show: true changes nothing", o["show_true"], 2)
    t("show: false hides an ice maker in a list", o["hide_ice"], ["Ice Bites"])
    t("a hidden item is not read", o["hide_not_collected"], 3)
    t(
        "tap actions off: nothing tappable, nothing fires",
        o["taps_off"],
        {"more": 0, "toggles": 0, "press": 0, "btn_disabled": True, "aria": ["true", "true"], "fired": [0, 0]},
    )
    t("background option", o["background"], [False, True, False])
    t("an unavailable switch can't be toggled", o["unavailable_switch"], ["true", 0, "sw off-line"])
    t("unrelated entities do not redraw", o["unrelated"], 0)
    t("a related change redraws", o["related"], [1, "40 °F"])
    t("a switch change redraws", o["ice_switch"], [2, [True, True]])
    t("a new ice maker appears", o["ice_found_later"], 3)
    t("css variables with defaults", o["css"], [True] * 9)
    t("config errors", o["errors"][:5], [
        "fridge-status-card: missing configuration.",
        "fridge-status-card: 'prefix' must be text, for example kitchen_refrigerator.",
        "fridge-status-card: 'show' has an unknown group 'nope'. Use compartments, flex_zone, setpoints, filter, ice, quiet_hours, cooling, features, sound, alerts.",
        "fridge-status-card: 'align' must be left, center or right.",
        "fridge-status-card: 'align' must be left, center or right.",
    ])
    t("a prefix alone is valid", o["errors"][5], "no error")
    t("card sizes", [o["sizes"][0], o["sizes"][1]], [6, {"columns": 12, "min_columns": 4}])
    t("stub config finds the prefix", o["stub"], [{"prefix": "kitchen_refrigerator"}, {"prefix": ""}])
    t("registered", o["registered"], True)
    t("picker preview", o["preview"], True)
    t("editor registered", o["ed_registered"], True)
    t(
        "editor: a tab per group",
        o["ed_tabs"],
        ["General", "Fridge and freezer", "Flex zone", "Setpoints", "Water filter", "Ice makers", "Ice quiet hours", "Cooling modes", "Door and light features", "Sound", "Alerts and updates"],
    )
    t("editor: tabs of shown groups are marked", o["ed_on"], ["compartments", "filter", "ice"])
    t("editor: general data", o["ed_general"], {"prefix": "kitchen_refrigerator", "background": True, "disable_tap_actions": False})
    t("editor: general fields", o["ed_general_schema"], ["prefix", "background", "disable_tap_actions"])
    t(
        "editor: compartments fields",
        o["ed_comp_schema"],
        ["_show", "align", "open_text", "closed_text", "fridge", "show", "entity", "show_door", "door", "name", "icon", "align", "freezer", "show", "entity", "show_door", "door", "name", "icon", "align"],
    )
    t(
        "editor: every group lists its items",
        o["ed_schemas"],
        {
            "flex_zone": ["_show", "mode", "door"],
            "setpoints": ["_show", "fridge", "freezer"],
            "filter": ["_show", "usage", "status", "reset"],
            "ice": ["_show", "status_label"],
            "quiet_hours": ["_show", "switch", "start", "end"],
            "cooling": ["_show", "rapid_fridge", "rapid_freezing", "ai_energy_mode", "defrost_delay"],
            "features": ["_show", "auto_door_opener", "autofill_pitcher", "brighten_gradually"],
            "sound": ["_show", "mode", "volume", "output", "alarm_muted"],
            "alerts": ["_show", "alarm_code", "defrost_active", "firmware_update"],
        },
    )
    t("editor: every item has show, entity, name and icon", o["ed_item_fields"], ["show", "entity", "name", "icon"])
    t("editor: name uses Home Assistant's name selector", o["ed_name_selector"], {"name": "name", "selector": {"entity_name": {}}, "context": {"entity": "entity"}})
    t("editor: every expandable section has data, even when unset (Home Assistant's form fails otherwise)", o["ed_sections"], {g: True for g in ["compartments", "flex_zone", "setpoints", "filter", "quiet_hours", "cooling", "features", "sound", "alerts"]})
    t("editor: a set item shows its entity, the others are empty", o["ed_sections_set"], [{"entity": "switch.q", "show": True}, {"show": True}])
    t("editor: section titles are not replaced by field labels", o["ed_labels"], ["Nighttime quiet mode", "Entity", "Filter status", "Show this group", "Disable tap actions"])
    t("editor: show switch follows the show list", o["ed_show_data"], [True, False])
    t("editor: general changes, prefix trimmed", o["ed_general_change"], {"prefix": "my_fridge", "background": False, "disable_tap_actions": True})
    t("editor: general defaults are not written", o["ed_general_clear"], {})
    t("editor: show switch adds the group", o["ed_show_on"], {"prefix": "kitchen_refrigerator", "show": ["compartments", "filter", "ice", "flex_zone"]})
    t("editor: show switch removes the group", o["ed_show_off"], ["filter", "ice"])
    t("editor: item values written, empty ones dropped", o["ed_item"], {"prefix": "kitchen_refrigerator", "cooling": {"rapid_fridge": {"entity": "switch.x", "name": "Fast"}}})
    t("editor: a plain entity id is shown as an item", o["ed_string_item"], {"entity": "select.x", "show": True})
    t("editor: an emptied group is removed", o["ed_empty_removed"], {"prefix": "kitchen_refrigerator"})
    t("editor: an unchanged form writes nothing", o["ed_no_change"], 0)
    t("editor: other settings are kept", o["ed_keeps"], {"prefix": "kitchen_refrigerator", "tap_action": 1, "compartments": {"align": "center"}, "show": ["compartments", "ice"], "filter": {"usage": {"name": "W"}}})
    t("editor: show defaults to on, and follows a hidden item", o["ed_show_defaults"], [False, True, False, True, True])
    t("editor: show: true is not written, show: false is", o["ed_show_written"], {"defrost_delay": {"show": False}})
    t("editor: door line and tile switches written the same way", o["ed_door_written"], {"freezer": {"show": False, "show_door": False}})
    t("editor: an ice maker form shows its state", o["ed_ice_show"], {"switch": "switch.a", "show": False})
    t("editor: an ice maker turned back on loses show", o["ed_ice_show_dropped"], [{"switch": "switch.a"}])
    t("editor: an ice maker turned off keeps show: false", o["ed_ice_show_off"], [{"switch": "switch.a", "show": False}])
    t("editor: an ice maker without show is shown as on", o["ed_ice_show_default"], {"switch": "switch.b", "show": True})
    t("editor: ice maker form fields", o["ed_ice_form_fields"], ["show", "switch", "status", "name", "icon"])
    t("editor: ice status label", o["ed_ice_label"], {"prefix": "kitchen_refrigerator", "ice": {"status_label": "Now"}})
    t("editor: cleared ice label", o["ed_ice_label_clear"], {"prefix": "kitchen_refrigerator"})
    t("editor: an ice list shows a form per item and survives the label", [o["ed_ice_forms"], o["ed_ice_array_to_object"]], [1, {"items": [{"switch": "switch.a", "status": "sensor.a"}], "status_label": "Q"}])
    t("editor: ice buttons without a list", o["ed_ice_buttons0"], ["Add an ice maker"])
    t("editor: add an ice maker (an empty entry until it is filled in)", o["ed_ice_add"], {"items": [{}]})
    t("editor: ice buttons with a list", o["ed_ice_buttons1"], ["Remove this ice maker", "Add an ice maker", "Find them from the prefix again"])
    t("editor: edit an ice maker", o["ed_ice_edit"], {"items": [{"switch": "switch.z", "status": "sensor.z", "name": "Z", "icon": "mdi:z"}]})
    t("editor: back to finding them", o["ed_ice_reset"], {"prefix": "kitchen_refrigerator"})
    t("editor: remove an ice maker", o["ed_ice_remove"], ["switch.b"])
    t("editor: tab switching", o["ed_tab"], ["ice"])
    t("no page errors", errors, [])
    print("ALL PASS" if all(results) else "FAILURES")
    return 0 if all(results) else 1


sys.exit(asyncio.run(main()))
