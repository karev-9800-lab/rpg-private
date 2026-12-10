(function(){"use strict";try{if(typeof document<"u"){var e=document.createElement("style");e.appendChild(document.createTextNode(`.p-dialog-mask{z-index:5000!important}#assistantTextProcessingModal.insideViewer .p-dialog-mask{z-index:9998!important}.assistant-modal.p-dialog{position:relative;max-width:100%;height:calc(100vh - 32px);max-height:calc(100vh - 32px);height:80%;width:min(1220px,90vw);resize:both;overflow:hidden;filter:drop-shadow(0 0 15px rgba(77,77,77,.5));color:var(--color-main-text);background-color:var(--color-main-background);border:0}.assistant-modal.p-dialog.assistant-modal--fullscreen,.assistant-modal.p-dialog.p-dialog-maximized{inset:0;width:100vw;max-width:none;height:100vh;max-height:none;margin:0;border-radius:0;resize:none;filter:none;transform:none}.assistant-modal.p-dialog.assistant-modal--fullscreen .p-dialog-header .p-dialog-maximize-button{display:none}.assistant-modal .p-dialog-header{position:absolute;top:0;left:0;right:0;z-index:2;min-height:calc(var(--default-clickable-area) + 20px);padding:4px;border:0;background:transparent;cursor:grab}.assistant-modal .p-dialog-header:active{cursor:grabbing}.assistant-modal .p-dialog-header .p-dialog-maximize-button{position:absolute;top:10px;left:10px;z-index:3;margin:0!important;color:var(--color-main-text);background-color:var(--color-main-background);border-radius:var(--border-radius-element);width:var(--default-clickable-area);height:var(--default-clickable-area)}.assistant-modal .p-dialog-header .p-dialog-maximize-button:hover{color:var(--color-main-text)!important;background-color:var(--color-background-hover)!important;border:none!important}.assistant-modal .p-dialog-content{padding:0;display:flex;flex:1 1 auto;height:100%;min-height:0;overflow:hidden}div[role=listbox]{z-index:100000}.close-button[data-v-bab5689f]{position:absolute;top:10px;right:10px;z-index:3;background-color:var(--color-main-background)}.assistant-modal--wrapper[data-v-bab5689f]{width:100%;display:flex;flex:1 1 auto;height:100%;min-height:0;overflow:hidden}.assistant-modal--content[data-v-bab5689f]{width:100%;margin:0 auto;padding:8px 16px 16px;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;flex:1 1 auto;height:100%;max-height:100%;min-height:0;overflow:hidden}.assistant-modal--content>h2[data-v-bab5689f]{display:flex;margin:12px 0 20px}.assistant-modal--content>h2 .icon[data-v-bab5689f]{margin-right:8px}.assistant-modal--content .form[data-v-bab5689f]{width:100%;flex:1 1 auto;height:100%;min-height:0;overflow:hidden}
._material-design-icon_yBoUo{display:flex;align-self:center;justify-self:center;align-items:center;justify-content:center}._ncFormBox_8ywSx{display:flex;flex-direction:column;gap:calc(1 * var(--default-grid-baseline))}._ncFormBox_8ywSx._ncFormBox_row_rN0Yz{flex-direction:row}._ncFormBox__item_ZKUg8{border-radius:var(--border-radius-small)!important}._ncFormBox_col_jXBwS{flex-direction:column}._ncFormBox_col_jXBwS ._ncFormBox__item_ZKUg8:first-child{border-start-start-radius:var(--border-radius-element)!important;border-start-end-radius:var(--border-radius-element)!important}._ncFormBox_col_jXBwS ._ncFormBox__item_ZKUg8:last-child{border-end-start-radius:var(--border-radius-element)!important;border-end-end-radius:var(--border-radius-element)!important}._ncFormBox_row_rN0Yz{flex-direction:row}._ncFormBox_row_rN0Yz ._ncFormBox__item_ZKUg8{flex:1 1}._ncFormBox_row_rN0Yz ._ncFormBox__item_ZKUg8:first-child{border-start-start-radius:var(--border-radius-element)!important;border-end-start-radius:var(--border-radius-element)!important}._ncFormBox_row_rN0Yz ._ncFormBox__item_ZKUg8:last-child{border-end-end-radius:var(--border-radius-element)!important;border-start-end-radius:var(--border-radius-element)!important}._material-design-icon_Xz4ev{display:flex;align-self:center;justify-self:center;align-items:center;justify-content:center}input._formBoxSwitch__input_oY7zN{margin:0;width:var(--default-clickable-area);position:absolute;inset-block:0;inset-inline-end:var(--form-element-label-offset);z-index:-1;opacity:0!important;height:auto;cursor:inherit}._material-design-icon_50Qhh{display:flex;align-self:center;justify-self:center;align-items:center;justify-content:center}._formBoxItem_0eB9U{--nc-form-box-item-border-width: 1px;--nc-form-box-item-min-height: 40px;--form-element-label-offset: calc(var(--border-radius-element) + var(--default-grid-baseline));--form-element-label-padding: calc(var(--form-element-label-offset) - var(--nc-form-box-item-border-width));--color-primary-element-extra-light: hsl(from var(--color-primary-element-light) h s calc(l*1.045) );--color-primary-element-extra-light-hover: hsl(from var(--color-primary-element-light-hover) h s calc(l*1.045) );position:relative;display:flex;align-items:center;gap:calc(2 * var(--default-grid-baseline));min-height:var(--nc-form-box-item-min-height);padding-inline:var(--form-element-label-padding);border:1px solid var(--color-primary-element-extra-light-hover);border-bottom-width:2px;border-radius:var(--border-radius-element);background-color:var(--color-primary-element-extra-light);color:var(--color-main-text);font-weight:var(--font-weight-element, normal);will-change:transform;transition-property:color,border-color,background-color,transform;transition-duration:var(--animation-quick);transition-timing-function:linear;-webkit-user-select:none;user-select:none;cursor:pointer}._formBoxItem_0eB9U *{cursor:inherit}._formBoxItem_0eB9U:has(:disabled){cursor:default;opacity:.5}._formBoxItem_0eB9U:hover:not(:has(:disabled)){color:var(--color-primary-element-light-text);background-color:var(--color-primary-element-extra-light-hover)}._formBoxItem_0eB9U:active:not(:disabled){transform:scale(.985)}._formBoxItem_0eB9U:has(:focus-visible){outline:2px solid var(--color-main-text);box-shadow:0 0 0 4px var(--color-main-background)}._formBoxItem__description_-Y9pr{font-weight:var(--font-weight-default, normal)}._formBoxItem_0eB9U._formBoxItem_legacy_K9-y2{--nc-form-box-item-border-width: 0px;border:none}._formBoxItem_0eB9U._formBoxItem_inverted_-wXyj ._formBoxItem__element_jngkO{color:var(--color-text-maxcontrast)}._formBoxItem_0eB9U._formBoxItem_inverted_-wXyj ._formBoxItem__description_-Y9pr{color:inherit}._formBoxItem__content_hRTkn{flex:1;display:flex;flex-direction:column;padding-block:calc(2 * var(--default-grid-baseline));overflow-wrap:anywhere}._formBoxItem__element_jngkO:after{content:"";position:absolute;inset:0}._formBoxItem__description_-Y9pr{color:var(--color-text-maxcontrast)}._formBoxItem__icon_udRxK{display:flex;align-items:center;justify-content:flex-end}._material-design-icon_lkvY0{display:flex;align-self:center;justify-self:center;align-items:center;justify-content:center}._formGroup_q7zVW{--form-element-label-offset: calc(var(--border-radius-element) + var(--default-grid-baseline));--form-group-content-gap: calc(2 * var(--default-grid-baseline))}._formGroup_q7zVW._formGroup_noGap_6A2Dx{--form-group-content-gap: 0}._formGroup__label_B0sqc{padding-inline:var(--form-element-label-offset);font-size:var(--font-size);font-weight:var(--font-weight-heading, bold)}._formGroup__description_V-dp-{padding-inline:var(--form-element-label-offset);color:var(--color-text-maxcontrast)}._formGroup__content_fXWHt{display:flex;flex-direction:column;gap:var(--form-group-content-gap);margin-block-start:calc(2.5 * var(--default-grid-baseline))}._formGroup__content_fXWHt._formGroup__content_only_o13JX{margin-block-start:0}
.material-design-icon[data-v-92fb182d]{display:flex;align-self:center;justify-self:center;align-items:center;justify-content:center}/*!
 * SPDX-FileCopyrightText: 2024 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */.header-menu[data-v-92fb182d]{position:relative;width:var(--header-height);height:var(--header-height)}.header-menu .header-menu__trigger[data-v-92fb182d]{--button-size: var(--header-height) !important;height:var(--header-height);opacity:.85;filter:none!important;color:var(--color-background-plain-text, var(--color-primary-text))!important}.header-menu .header-menu__trigger[data-v-92fb182d]:focus-visible{outline:none!important;box-shadow:none!important}.header-menu .header-menu__trigger[data-v-92fb182d] .button-vue__icon svg,.header-menu .header-menu__trigger[data-v-92fb182d] .button-vue__icon:not(:has(svg)){mask:var(--header-menu-icon-mask, none)}.header-menu--opened .header-menu__trigger[data-v-92fb182d],.header-menu__trigger[data-v-92fb182d]:hover,.header-menu__trigger[data-v-92fb182d]:focus,.header-menu__trigger[data-v-92fb182d]:active{opacity:1}@media only screen and (max-width:512px){.header-menu[data-v-92fb182d]{width:var(--default-clickable-area)}.header-menu .header-menu__trigger[data-v-92fb182d]{--button-size: var(--default-clickable-area) !important}}`)),document.head.appendChild(e)}}catch(r){console.error("vite-plugin-css-injected-by-js",r)}})();
import{C as ce}from"./MediaField-j_un-OMH.chunk.mjs";import{m as pt,k as H,C as Ut,n as it,q as z,F as Ht,N as I,S as L,B as w,r as Ft,z as be,t as pe,u as st,v as me,w as St,P as nt,Q as ge,x as ct,y as $t,R as wt,A as Rt,D as Zt,K as fe,W as Kt,U as Xt,L as he,E as U,G as Z,I as Ct,H as ve,J as ye,M as Yt,O as ke,V as xe,X as Se,_ as $e}from"./assistant-DR_f0juD.chunk.mjs";import{a7 as we,m as k,o as S,c as O,a as M,G as _,s as Gt,t as at,z as D,a0 as Wt,p as qt,q as B,w as N,b as j,l as lt,B as mt,a8 as Ce,i as _e,f as F,a4 as Pe,F as Oe}from"./be-tarask-Byvv0Zj7.chunk.mjs";import{b as Te,u as Le}from"./NcModal-JfgOCUB_.chunk.mjs";import{A as je}from"./AssistantTextProcessingForm-CdrLSxdu.chunk.mjs";import{e as Ee}from"./index-D4iPqTGN.chunk.mjs";import{_ as Ie}from"./_plugin-vue_export-helper-RS-qxU5_.chunk.mjs";import"./index-BzuNIGBx.chunk.mjs";import"./index-BIhdbnbV.chunk.mjs";import"./index-CVe7Z3Wv.chunk.mjs";import"./index-BVrTKNZM.chunk.mjs";import"./index-CApa3Yib.chunk.mjs";import"./utils-l491dRVH.chunk.mjs";import"./FolderPlusOutline-D7j6eylo.chunk.mjs";import"./constants-C5ZyRpWP.chunk.mjs";import"./dav-BVER44hl.chunk.mjs";import"./NcSelect-C2h35rUW.chunk.mjs";import"./NcIconToggleSwitch-DxJWH4zD.chunk.mjs";import"./NcTextField.vue_vue_type_script_setup_true_lang-Da7QIIWH.chunk.mjs";import"./index-DzlJ-ZB3.chunk.mjs";import"./Creation-hUQQ4rzk.chunk.mjs";import"./NcActionRouter-BCuKxmqF.chunk.mjs";import"./NcRichContenteditable-Dv5VuLct.chunk.mjs";import"./referencePickerModal-DoGkDT4I.chunk.mjs";import"./colors-7o4NCUU9.chunk.mjs";import"./NcDateTime.vue_vue_type_script_setup_true_lang-_BOUAAD3.chunk.mjs";import"./index-C3zROEB3.chunk.mjs";import"./index-BrQXkKub.chunk.mjs";import"./Memory-q9l-L2Zk.chunk.mjs";import"./NcProfileHoverCard-F_dXNeOu.chunk.mjs";import"./AssistantIcon-CCGyqxI3.chunk.mjs";function R(...e){if(e){let o=[];for(let n=0;n<e.length;n++){let r=e[n];if(!r)continue;let a=typeof r;if(a==="string"||a==="number")o.push(r);else if(a==="object"){let i=Array.isArray(r)?[R(...r)]:Object.entries(r).map(([l,u])=>u?l:void 0);o=i.length?o.concat(i.filter(l=>!!l)):o}}return o.join(" ").trim()}}var rt={};function ze(e="pui_id_"){return Object.hasOwn(rt,e)||(rt[e]=0),rt[e]++,`${e}${rt[e]}`}function Ae(){let e=[],o=(l,u,d=999)=>{let s=a(l,u,d),c=s.value+(s.key===l?0:d)+1;return e.push({key:l,value:c}),c},n=l=>{e=e.filter(u=>u.value!==l)},r=(l,u)=>a(l).value,a=(l,u,d=0)=>[...e].reverse().find(s=>!0)||{key:l,value:d},i=l=>l&&parseInt(l.style.zIndex,10)||0;return{get:i,set:(l,u,d)=>{u&&(u.style.zIndex=String(o(l,!0,d)))},clear:l=>{l&&(n(i(l)),l.style.zIndex="")},getCurrent:l=>r(l)}}var bt=Ae(),A={_loadedStyleNames:new Set,getLoadedStyleNames:function(){return this._loadedStyleNames},isStyleNameLoaded:function(e){return this._loadedStyleNames.has(e)},setLoadedStyleName:function(e){this._loadedStyleNames.add(e)},deleteLoadedStyleName:function(e){this._loadedStyleNames.delete(e)},clearLoadedStyleNames:function(){this._loadedStyleNames.clear()}};function De(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"pc",o=we();return"".concat(e).concat(o.replace("v-","").replaceAll("-","_"))}var _t=w.extend({name:"common"});function Y(e){"@babel/helpers - typeof";return Y=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},Y(e)}function Be(e){return te(e)||Me(e)||Qt(e)||Jt()}function Me(e){if(typeof Symbol<"u"&&e[Symbol.iterator]!=null||e["@@iterator"]!=null)return Array.from(e)}function K(e,o){return te(e)||Ve(e,o)||Qt(e,o)||Jt()}function Jt(){throw new TypeError(`Invalid attempt to destructure non-iterable instance.
In order to be iterable, non-array objects must have a [Symbol.iterator]() method.`)}function Qt(e,o){if(e){if(typeof e=="string")return gt(e,o);var n={}.toString.call(e).slice(8,-1);return n==="Object"&&e.constructor&&(n=e.constructor.name),n==="Map"||n==="Set"?Array.from(e):n==="Arguments"||/^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(n)?gt(e,o):void 0}}function gt(e,o){(o==null||o>e.length)&&(o=e.length);for(var n=0,r=Array(o);n<o;n++)r[n]=e[n];return r}function Ve(e,o){var n=e==null?null:typeof Symbol<"u"&&e[Symbol.iterator]||e["@@iterator"];if(n!=null){var r,a,i,l,u=[],d=!0,s=!1;try{if(i=(n=n.call(e)).next,o===0){if(Object(n)!==n)return;d=!1}else for(;!(d=(r=i.call(n)).done)&&(u.push(r.value),u.length!==o);d=!0);}catch(c){s=!0,a=c}finally{try{if(!d&&n.return!=null&&(l=n.return(),Object(l)!==l))return}finally{if(s)throw a}}return u}}function te(e){if(Array.isArray(e))return e}function Pt(e,o){var n=Object.keys(e);if(Object.getOwnPropertySymbols){var r=Object.getOwnPropertySymbols(e);o&&(r=r.filter(function(a){return Object.getOwnPropertyDescriptor(e,a).enumerable})),n.push.apply(n,r)}return n}function h(e){for(var o=1;o<arguments.length;o++){var n=arguments[o]!=null?arguments[o]:{};o%2?Pt(Object(n),!0).forEach(function(r){X(e,r,n[r])}):Object.getOwnPropertyDescriptors?Object.defineProperties(e,Object.getOwnPropertyDescriptors(n)):Pt(Object(n)).forEach(function(r){Object.defineProperty(e,r,Object.getOwnPropertyDescriptor(n,r))})}return e}function X(e,o,n){return(o=Ne(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function Ne(e){var o=Ue(e,"string");return Y(o)=="symbol"?o:o+""}function Ue(e,o){if(Y(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(Y(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var ut={name:"BaseComponent",props:{pt:{type:Object,default:void 0},ptOptions:{type:Object,default:void 0},unstyled:{type:Boolean,default:void 0},dt:{type:Object,default:void 0}},inject:{$parentInstance:{default:void 0}},watch:{isUnstyled:{immediate:!0,handler:function(e){I.off("theme:change",this._loadCoreStyles),e||(this._loadCoreStyles(),this._themeChangeListener(this._loadCoreStyles))}},dt:{immediate:!0,handler:function(e,o){var n=this;I.off("theme:change",this._themeScopedListener),e?(this._loadScopedThemeStyles(e),this._themeScopedListener=function(){return n._loadScopedThemeStyles(e)},this._themeChangeListener(this._themeScopedListener)):this._unloadScopedThemeStyles()}}},scopedStyleEl:void 0,rootEl:void 0,uid:void 0,$attrSelector:void 0,beforeCreate:function(){var e,o,n,r,a,i,l,u,d,s,c,m=(e=this.pt)===null||e===void 0?void 0:e._usept,p=m?(o=this.pt)===null||o===void 0||(o=o.originalValue)===null||o===void 0?void 0:o[this.$.type.name]:void 0,g=m?(n=this.pt)===null||n===void 0||(n=n.value)===null||n===void 0?void 0:n[this.$.type.name]:this.pt;(r=g||p)===null||r===void 0||(r=r.hooks)===null||r===void 0||(a=r.onBeforeCreate)===null||a===void 0||a.call(r);var x=(i=this.$primevueConfig)===null||i===void 0||(i=i.pt)===null||i===void 0?void 0:i._usept,C=x?(l=this.$primevue)===null||l===void 0||(l=l.config)===null||l===void 0||(l=l.pt)===null||l===void 0?void 0:l.originalValue:void 0,$=x?(u=this.$primevue)===null||u===void 0||(u=u.config)===null||u===void 0||(u=u.pt)===null||u===void 0?void 0:u.value:(d=this.$primevue)===null||d===void 0||(d=d.config)===null||d===void 0?void 0:d.pt;(s=$||C)===null||s===void 0||(s=s[this.$.type.name])===null||s===void 0||(s=s.hooks)===null||s===void 0||(c=s.onBeforeCreate)===null||c===void 0||c.call(s),this.$attrSelector=De(),this.uid=this.$attrs.id||this.$attrSelector.replace("pc","pv_id_")},created:function(){this._hook("onCreated")},beforeMount:function(){var e;this.rootEl=be(pe(this.$el)?this.$el:(e=this.$el)===null||e===void 0?void 0:e.parentElement,"[".concat(this.$attrSelector,"]")),this.rootEl&&(this.rootEl.$pc=h({name:this.$.type.name,attrSelector:this.$attrSelector},this.$params)),this._loadStyles(),this._hook("onBeforeMount")},mounted:function(){this._hook("onMounted")},beforeUpdate:function(){this._hook("onBeforeUpdate")},updated:function(){this._hook("onUpdated")},beforeUnmount:function(){this._hook("onBeforeUnmount")},unmounted:function(){this._removeThemeListeners(),this._unloadScopedThemeStyles(),this._hook("onUnmounted")},methods:{_hook:function(e){if(!this.$options.hostName){var o=this._usePT(this._getPT(this.pt,this.$.type.name),this._getOptionValue,"hooks.".concat(e)),n=this._useDefaultPT(this._getOptionValue,"hooks.".concat(e));o?.(),n?.()}},_mergeProps:function(e){for(var o=arguments.length,n=new Array(o>1?o-1:0),r=1;r<o;r++)n[r-1]=arguments[r];return Ft(e)?e.apply(void 0,n):k.apply(void 0,n)},_load:function(){A.isStyleNameLoaded("base")||(w.loadCSS(this.$styleOptions),this._loadGlobalStyles(),A.setLoadedStyleName("base")),this._loadThemeStyles()},_loadStyles:function(){this._load(),this._themeChangeListener(this._load)},_loadCoreStyles:function(){var e,o;!A.isStyleNameLoaded((e=this.$style)===null||e===void 0?void 0:e.name)&&(o=this.$style)!==null&&o!==void 0&&o.name&&(_t.loadCSS(this.$styleOptions),this.$options.style&&this.$style.loadCSS(this.$styleOptions),A.setLoadedStyleName(this.$style.name))},_loadGlobalStyles:function(){var e=this._useGlobalPT(this._getOptionValue,"global.css",this.$params);it(e)&&w.load(e,h({name:"global"},this.$styleOptions))},_loadThemeStyles:function(){var e,o;if(!(this.isUnstyled||this.$theme==="none")){if(!L.isStyleNameLoaded("common")){var n,r,a=((n=this.$style)===null||n===void 0||(r=n.getCommonTheme)===null||r===void 0?void 0:r.call(n))||{},i=a.primitive,l=a.semantic,u=a.global,d=a.style;w.load(i?.css,h({name:"primitive-variables"},this.$styleOptions)),w.load(l?.css,h({name:"semantic-variables"},this.$styleOptions)),w.load(u?.css,h({name:"global-variables"},this.$styleOptions)),w.loadStyle(h({name:"global-style"},this.$styleOptions),d),L.setLoadedStyleName("common")}if(!L.isStyleNameLoaded((e=this.$style)===null||e===void 0?void 0:e.name)&&(o=this.$style)!==null&&o!==void 0&&o.name){var s,c,m,p,g=((s=this.$style)===null||s===void 0||(c=s.getComponentTheme)===null||c===void 0?void 0:c.call(s))||{},x=g.css,C=g.style;(m=this.$style)===null||m===void 0||m.load(x,h({name:"".concat(this.$style.name,"-variables")},this.$styleOptions)),(p=this.$style)===null||p===void 0||p.loadStyle(h({name:"".concat(this.$style.name,"-style")},this.$styleOptions),C),L.setLoadedStyleName(this.$style.name)}if(!L.isStyleNameLoaded("layer-order")){var $,b,y=($=this.$style)===null||$===void 0||(b=$.getLayerOrderThemeCSS)===null||b===void 0?void 0:b.call($);w.load(y,h({name:"layer-order",first:!0},this.$styleOptions)),L.setLoadedStyleName("layer-order")}}},_loadScopedThemeStyles:function(e){var o,n,r,a=((o=this.$style)===null||o===void 0||(n=o.getPresetTheme)===null||n===void 0?void 0:n.call(o,e,"[".concat(this.$attrSelector,"]")))||{},i=a.css,l=(r=this.$style)===null||r===void 0?void 0:r.load(i,h({name:"".concat(this.$attrSelector,"-").concat(this.$style.name)},this.$styleOptions));this.scopedStyleEl=l.el},_unloadScopedThemeStyles:function(){var e;(e=this.scopedStyleEl)===null||e===void 0||(e=e.value)===null||e===void 0||e.remove()},_themeChangeListener:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:function(){};A.clearLoadedStyleNames(),I.on("theme:change",e)},_removeThemeListeners:function(){I.off("theme:change",this._loadCoreStyles),I.off("theme:change",this._load),I.off("theme:change",this._themeScopedListener)},_getHostInstance:function(e){return e?this.$options.hostName?e.$.type.name===this.$options.hostName?e:this._getHostInstance(e.$parentInstance):e.$parentInstance:void 0},_getPropValue:function(e){var o;return this[e]||((o=this._getHostInstance(this))===null||o===void 0?void 0:o[e])},_getOptionValue:function(e){var o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:"",n=arguments.length>2&&arguments[2]!==void 0?arguments[2]:{};return Ht(e,o,n)},_getPTValue:function(){var e,o=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},n=arguments.length>1&&arguments[1]!==void 0?arguments[1]:"",r=arguments.length>2&&arguments[2]!==void 0?arguments[2]:{},a=arguments.length>3&&arguments[3]!==void 0?arguments[3]:!0,i=/./g.test(n)&&!!r[n.split(".")[0]],l=this._getPropValue("ptOptions")||((e=this.$primevueConfig)===null||e===void 0?void 0:e.ptOptions)||{},u=l.mergeSections,d=u===void 0?!0:u,s=l.mergeProps,c=s===void 0?!1:s,m=a?i?this._useGlobalPT(this._getPTClassValue,n,r):this._useDefaultPT(this._getPTClassValue,n,r):void 0,p=i?void 0:this._getPTSelf(o,this._getPTClassValue,n,h(h({},r),{},{global:m||{}})),g=this._getPTDatasets(n);return d||!d&&p?c?this._mergeProps(c,m,p,g):h(h(h({},m),p),g):h(h({},p),g)},_getPTSelf:function(){for(var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},o=arguments.length,n=new Array(o>1?o-1:0),r=1;r<o;r++)n[r-1]=arguments[r];return k(this._usePT.apply(this,[this._getPT(e,this.$name)].concat(n)),this._usePT.apply(this,[this.$_attrsPT].concat(n)))},_getPTDatasets:function(){var e,o,n=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"",r="data-pc-",a=n==="root"&&it((e=this.pt)===null||e===void 0?void 0:e["data-pc-section"]);return n!=="transition"&&h(h({},n==="root"&&h(h(X({},"".concat(r,"name"),z(a?(o=this.pt)===null||o===void 0?void 0:o["data-pc-section"]:this.$.type.name)),a&&X({},"".concat(r,"extend"),z(this.$.type.name))),{},X({},"".concat(this.$attrSelector),""))),{},X({},"".concat(r,"section"),z(n)))},_getPTClassValue:function(){var e=this._getOptionValue.apply(this,arguments);return H(e)||Ut(e)?{class:e}:e},_getPT:function(e){var o=this,n=arguments.length>1&&arguments[1]!==void 0?arguments[1]:"",r=arguments.length>2?arguments[2]:void 0,a=function(i){var l,u=arguments.length>1&&arguments[1]!==void 0?arguments[1]:!1,d=r?r(i):i,s=z(n),c=z(o.$name);return(l=u?s!==c?d?.[s]:void 0:d?.[s])!==null&&l!==void 0?l:d};return e!=null&&e.hasOwnProperty("_usept")?{_usept:e._usept,originalValue:a(e.originalValue),value:a(e.value)}:a(e,!0)},_usePT:function(e,o,n,r){var a=function(g){return o(g,n,r)};if(e!=null&&e.hasOwnProperty("_usept")){var i,l=e._usept||((i=this.$primevueConfig)===null||i===void 0?void 0:i.ptOptions)||{},u=l.mergeSections,d=u===void 0?!0:u,s=l.mergeProps,c=s===void 0?!1:s,m=a(e.originalValue),p=a(e.value);return m===void 0&&p===void 0?void 0:H(p)?p:H(m)?m:d||!d&&p?c?this._mergeProps(c,m,p):h(h({},m),p):p}return a(e)},_useGlobalPT:function(e,o,n){return this._usePT(this.globalPT,e,o,n)},_useDefaultPT:function(e,o,n){return this._usePT(this.defaultPT,e,o,n)},ptm:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"",o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{};return this._getPTValue(this.pt,e,h(h({},this.$params),o))},ptmi:function(){var e,o=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"",n=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{},r=k(this.$_attrsWithoutPT,this.ptm(o,n));return r?.hasOwnProperty("id")&&((e=r.id)!==null&&e!==void 0||(r.id=this.$id)),r},ptmo:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:"",n=arguments.length>2&&arguments[2]!==void 0?arguments[2]:{};return this._getPTValue(e,o,h({instance:this},n),!1)},cx:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"",o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{};return this.isUnstyled?void 0:this._getOptionValue(this.$style.classes,e,h(h({},this.$params),o))},sx:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"",o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:!0,n=arguments.length>2&&arguments[2]!==void 0?arguments[2]:{};if(o){var r=this._getOptionValue(this.$style.inlineStyles,e,h(h({},this.$params),n)),a=this._getOptionValue(_t.inlineStyles,e,h(h({},this.$params),n));return[a,r]}}},computed:{globalPT:function(){var e,o=this;return this._getPT((e=this.$primevueConfig)===null||e===void 0?void 0:e.pt,void 0,function(n){return pt(n,{instance:o})})},defaultPT:function(){var e,o=this;return this._getPT((e=this.$primevueConfig)===null||e===void 0?void 0:e.pt,void 0,function(n){return o._getOptionValue(n,o.$name,h({},o.$params))||pt(n,h({},o.$params))})},isUnstyled:function(){var e;return this.unstyled!==void 0?this.unstyled:(e=this.$primevueConfig)===null||e===void 0?void 0:e.unstyled},$id:function(){return this.$attrs.id||this.uid},$inProps:function(){var e,o=Object.keys(((e=this.$.vnode)===null||e===void 0?void 0:e.props)||{});return Object.fromEntries(Object.entries(this.$props).filter(function(n){var r=K(n,1),a=r[0];return o?.includes(a)}))},$theme:function(){var e;return(e=this.$primevueConfig)===null||e===void 0?void 0:e.theme},$style:function(){return h(h({classes:void 0,inlineStyles:void 0,load:function(){},loadCSS:function(){},loadStyle:function(){}},(this._getHostInstance(this)||{}).$style),this.$options.style)},$styleOptions:function(){var e;return{nonce:(e=this.$primevueConfig)===null||e===void 0||(e=e.csp)===null||e===void 0?void 0:e.nonce}},$primevueConfig:function(){var e;return(e=this.$primevue)===null||e===void 0?void 0:e.config},$name:function(){return this.$options.hostName||this.$.type.name},$params:function(){var e=this._getHostInstance(this)||this.$parent;return{instance:this,props:this.$props,state:this.$data,attrs:this.$attrs,parent:{instance:e,props:e?.$props,state:e?.$data,attrs:e?.$attrs}}},$_attrsPT:function(){return Object.entries(this.$attrs||{}).filter(function(e){var o=K(e,1),n=o[0];return n?.startsWith("pt:")}).reduce(function(e,o){var n=K(o,2),r=n[0],a=n[1],i=r.split(":"),l=Be(i),u=gt(l).slice(1);return u?.reduce(function(d,s,c,m){return!d[s]&&(d[s]=c===m.length-1?a:{}),d[s]},e),e},{})},$_attrsWithoutPT:function(){return Object.entries(this.$attrs||{}).filter(function(e){var o=K(e,1),n=o[0];return!(n!=null&&n.startsWith("pt:"))}).reduce(function(e,o){var n=K(o,2),r=n[0],a=n[1];return e[r]=a,e},{})}}},He=`
.p-icon {
    display: inline-block;
    vertical-align: baseline;
    flex-shrink: 0;
}

.p-icon-spin {
    -webkit-animation: p-icon-spin 2s infinite linear;
    animation: p-icon-spin 2s infinite linear;
}

@-webkit-keyframes p-icon-spin {
    0% {
        -webkit-transform: rotate(0deg);
        transform: rotate(0deg);
    }
    100% {
        -webkit-transform: rotate(359deg);
        transform: rotate(359deg);
    }
}

@keyframes p-icon-spin {
    0% {
        -webkit-transform: rotate(0deg);
        transform: rotate(0deg);
    }
    100% {
        -webkit-transform: rotate(359deg);
        transform: rotate(359deg);
    }
}
`,Fe=w.extend({name:"baseicon",css:He});function G(e){"@babel/helpers - typeof";return G=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},G(e)}function Ot(e,o){var n=Object.keys(e);if(Object.getOwnPropertySymbols){var r=Object.getOwnPropertySymbols(e);o&&(r=r.filter(function(a){return Object.getOwnPropertyDescriptor(e,a).enumerable})),n.push.apply(n,r)}return n}function Tt(e){for(var o=1;o<arguments.length;o++){var n=arguments[o]!=null?arguments[o]:{};o%2?Ot(Object(n),!0).forEach(function(r){Re(e,r,n[r])}):Object.getOwnPropertyDescriptors?Object.defineProperties(e,Object.getOwnPropertyDescriptors(n)):Ot(Object(n)).forEach(function(r){Object.defineProperty(e,r,Object.getOwnPropertyDescriptor(n,r))})}return e}function Re(e,o,n){return(o=Ze(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function Ze(e){var o=Ke(e,"string");return G(o)=="symbol"?o:o+""}function Ke(e,o){if(G(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(G(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var dt={name:"BaseIcon",extends:ut,props:{label:{type:String,default:void 0},spin:{type:Boolean,default:!1}},style:Fe,provide:function(){return{$pcIcon:this,$parentInstance:this}},methods:{pti:function(){var e=st(this.label);return Tt(Tt({},!this.isUnstyled&&{class:["p-icon",{"p-icon-spin":this.spin}]}),{},{role:e?void 0:"img","aria-label":e?void 0:this.label,"aria-hidden":e})}}},ee={name:"TimesIcon",extends:dt};function Xe(e){return qe(e)||We(e)||Ge(e)||Ye()}function Ye(){throw new TypeError(`Invalid attempt to spread non-iterable instance.
In order to be iterable, non-array objects must have a [Symbol.iterator]() method.`)}function Ge(e,o){if(e){if(typeof e=="string")return ft(e,o);var n={}.toString.call(e).slice(8,-1);return n==="Object"&&e.constructor&&(n=e.constructor.name),n==="Map"||n==="Set"?Array.from(e):n==="Arguments"||/^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(n)?ft(e,o):void 0}}function We(e){if(typeof Symbol<"u"&&e[Symbol.iterator]!=null||e["@@iterator"]!=null)return Array.from(e)}function qe(e){if(Array.isArray(e))return ft(e)}function ft(e,o){(o==null||o>e.length)&&(o=e.length);for(var n=0,r=Array(o);n<o;n++)r[n]=e[n];return r}function Je(e,o,n,r,a,i){return S(),O("svg",k({width:"14",height:"14",viewBox:"0 0 14 14",fill:"none",xmlns:"http://www.w3.org/2000/svg"},e.pti()),Xe(o[0]||(o[0]=[M("path",{d:"M8.01186 7.00933L12.27 2.75116C12.341 2.68501 12.398 2.60524 12.4375 2.51661C12.4769 2.42798 12.4982 2.3323 12.4999 2.23529C12.5016 2.13827 12.4838 2.0419 12.4474 1.95194C12.4111 1.86197 12.357 1.78024 12.2884 1.71163C12.2198 1.64302 12.138 1.58893 12.0481 1.55259C11.9581 1.51625 11.8617 1.4984 11.7647 1.50011C11.6677 1.50182 11.572 1.52306 11.4834 1.56255C11.3948 1.60204 11.315 1.65898 11.2488 1.72997L6.99067 5.98814L2.7325 1.72997C2.59553 1.60234 2.41437 1.53286 2.22718 1.53616C2.03999 1.53946 1.8614 1.61529 1.72901 1.74767C1.59663 1.88006 1.5208 2.05865 1.5175 2.24584C1.5142 2.43303 1.58368 2.61419 1.71131 2.75116L5.96948 7.00933L1.71131 11.2675C1.576 11.403 1.5 11.5866 1.5 11.7781C1.5 11.9696 1.576 12.1532 1.71131 12.2887C1.84679 12.424 2.03043 12.5 2.2219 12.5C2.41338 12.5 2.59702 12.424 2.7325 12.2887L6.99067 8.03052L11.2488 12.2887C11.3843 12.424 11.568 12.5 11.7594 12.5C11.9509 12.5 12.1346 12.424 12.27 12.2887C12.4053 12.1532 12.4813 11.9696 12.4813 11.7781C12.4813 11.5866 12.4053 11.403 12.27 11.2675L8.01186 7.00933Z",fill:"currentColor"},null,-1)])),16)}ee.render=Je;var oe={name:"WindowMaximizeIcon",extends:dt};function Qe(e){return no(e)||oo(e)||eo(e)||to()}function to(){throw new TypeError(`Invalid attempt to spread non-iterable instance.
In order to be iterable, non-array objects must have a [Symbol.iterator]() method.`)}function eo(e,o){if(e){if(typeof e=="string")return ht(e,o);var n={}.toString.call(e).slice(8,-1);return n==="Object"&&e.constructor&&(n=e.constructor.name),n==="Map"||n==="Set"?Array.from(e):n==="Arguments"||/^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(n)?ht(e,o):void 0}}function oo(e){if(typeof Symbol<"u"&&e[Symbol.iterator]!=null||e["@@iterator"]!=null)return Array.from(e)}function no(e){if(Array.isArray(e))return ht(e)}function ht(e,o){(o==null||o>e.length)&&(o=e.length);for(var n=0,r=Array(o);n<o;n++)r[n]=e[n];return r}function ro(e,o,n,r,a,i){return S(),O("svg",k({width:"14",height:"14",viewBox:"0 0 14 14",fill:"none",xmlns:"http://www.w3.org/2000/svg"},e.pti()),Qe(o[0]||(o[0]=[M("path",{"fill-rule":"evenodd","clip-rule":"evenodd",d:"M7 14H11.8C12.3835 14 12.9431 13.7682 13.3556 13.3556C13.7682 12.9431 14 12.3835 14 11.8V2.2C14 1.61652 13.7682 1.05694 13.3556 0.644365C12.9431 0.231785 12.3835 0 11.8 0H2.2C1.61652 0 1.05694 0.231785 0.644365 0.644365C0.231785 1.05694 0 1.61652 0 2.2V7C0 7.15913 0.063214 7.31174 0.175736 7.42426C0.288258 7.53679 0.44087 7.6 0.6 7.6C0.75913 7.6 0.911742 7.53679 1.02426 7.42426C1.13679 7.31174 1.2 7.15913 1.2 7V2.2C1.2 1.93478 1.30536 1.68043 1.49289 1.49289C1.68043 1.30536 1.93478 1.2 2.2 1.2H11.8C12.0652 1.2 12.3196 1.30536 12.5071 1.49289C12.6946 1.68043 12.8 1.93478 12.8 2.2V11.8C12.8 12.0652 12.6946 12.3196 12.5071 12.5071C12.3196 12.6946 12.0652 12.8 11.8 12.8H7C6.84087 12.8 6.68826 12.8632 6.57574 12.9757C6.46321 13.0883 6.4 13.2409 6.4 13.4C6.4 13.5591 6.46321 13.7117 6.57574 13.8243C6.68826 13.9368 6.84087 14 7 14ZM9.77805 7.42192C9.89013 7.534 10.0415 7.59788 10.2 7.59995C10.3585 7.59788 10.5099 7.534 10.622 7.42192C10.7341 7.30985 10.798 7.15844 10.8 6.99995V3.94242C10.8066 3.90505 10.8096 3.86689 10.8089 3.82843C10.8079 3.77159 10.7988 3.7157 10.7824 3.6623C10.756 3.55552 10.701 3.45698 10.622 3.37798C10.5099 3.2659 10.3585 3.20202 10.2 3.19995H7.00002C6.84089 3.19995 6.68828 3.26317 6.57576 3.37569C6.46324 3.48821 6.40002 3.64082 6.40002 3.79995C6.40002 3.95908 6.46324 4.11169 6.57576 4.22422C6.68828 4.33674 6.84089 4.39995 7.00002 4.39995H8.80006L6.19997 7.00005C6.10158 7.11005 6.04718 7.25246 6.04718 7.40005C6.04718 7.54763 6.10158 7.69004 6.19997 7.80005C6.30202 7.91645 6.44561 7.98824 6.59997 8.00005C6.75432 7.98824 6.89791 7.91645 6.99997 7.80005L9.60002 5.26841V6.99995C9.6021 7.15844 9.66598 7.30985 9.77805 7.42192ZM1.4 14H3.8C4.17066 13.9979 4.52553 13.8498 4.78763 13.5877C5.04973 13.3256 5.1979 12.9707 5.2 12.6V10.2C5.1979 9.82939 5.04973 9.47452 4.78763 9.21242C4.52553 8.95032 4.17066 8.80215 3.8 8.80005H1.4C1.02934 8.80215 0.674468 8.95032 0.412371 9.21242C0.150274 9.47452 0.00210008 9.82939 0 10.2V12.6C0.00210008 12.9707 0.150274 13.3256 0.412371 13.5877C0.674468 13.8498 1.02934 13.9979 1.4 14ZM1.25858 10.0586C1.29609 10.0211 1.34696 10 1.4 10H3.8C3.85304 10 3.90391 10.0211 3.94142 10.0586C3.97893 10.0961 4 10.147 4 10.2V12.6C4 12.6531 3.97893 12.704 3.94142 12.7415C3.90391 12.779 3.85304 12.8 3.8 12.8H1.4C1.34696 12.8 1.29609 12.779 1.25858 12.7415C1.22107 12.704 1.2 12.6531 1.2 12.6V10.2C1.2 10.147 1.22107 10.0961 1.25858 10.0586Z",fill:"currentColor"},null,-1)])),16)}oe.render=ro;var ne={name:"WindowMinimizeIcon",extends:dt};function io(e){return uo(e)||so(e)||lo(e)||ao()}function ao(){throw new TypeError(`Invalid attempt to spread non-iterable instance.
In order to be iterable, non-array objects must have a [Symbol.iterator]() method.`)}function lo(e,o){if(e){if(typeof e=="string")return vt(e,o);var n={}.toString.call(e).slice(8,-1);return n==="Object"&&e.constructor&&(n=e.constructor.name),n==="Map"||n==="Set"?Array.from(e):n==="Arguments"||/^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(n)?vt(e,o):void 0}}function so(e){if(typeof Symbol<"u"&&e[Symbol.iterator]!=null||e["@@iterator"]!=null)return Array.from(e)}function uo(e){if(Array.isArray(e))return vt(e)}function vt(e,o){(o==null||o>e.length)&&(o=e.length);for(var n=0,r=Array(o);n<o;n++)r[n]=e[n];return r}function co(e,o,n,r,a,i){return S(),O("svg",k({width:"14",height:"14",viewBox:"0 0 14 14",fill:"none",xmlns:"http://www.w3.org/2000/svg"},e.pti()),io(o[0]||(o[0]=[M("path",{"fill-rule":"evenodd","clip-rule":"evenodd",d:"M11.8 0H2.2C1.61652 0 1.05694 0.231785 0.644365 0.644365C0.231785 1.05694 0 1.61652 0 2.2V7C0 7.15913 0.063214 7.31174 0.175736 7.42426C0.288258 7.53679 0.44087 7.6 0.6 7.6C0.75913 7.6 0.911742 7.53679 1.02426 7.42426C1.13679 7.31174 1.2 7.15913 1.2 7V2.2C1.2 1.93478 1.30536 1.68043 1.49289 1.49289C1.68043 1.30536 1.93478 1.2 2.2 1.2H11.8C12.0652 1.2 12.3196 1.30536 12.5071 1.49289C12.6946 1.68043 12.8 1.93478 12.8 2.2V11.8C12.8 12.0652 12.6946 12.3196 12.5071 12.5071C12.3196 12.6946 12.0652 12.8 11.8 12.8H7C6.84087 12.8 6.68826 12.8632 6.57574 12.9757C6.46321 13.0883 6.4 13.2409 6.4 13.4C6.4 13.5591 6.46321 13.7117 6.57574 13.8243C6.68826 13.9368 6.84087 14 7 14H11.8C12.3835 14 12.9431 13.7682 13.3556 13.3556C13.7682 12.9431 14 12.3835 14 11.8V2.2C14 1.61652 13.7682 1.05694 13.3556 0.644365C12.9431 0.231785 12.3835 0 11.8 0ZM6.368 7.952C6.44137 7.98326 6.52025 7.99958 6.6 8H9.8C9.95913 8 10.1117 7.93678 10.2243 7.82426C10.3368 7.71174 10.4 7.55913 10.4 7.4C10.4 7.24087 10.3368 7.08826 10.2243 6.97574C10.1117 6.86321 9.95913 6.8 9.8 6.8H8.048L10.624 4.224C10.73 4.11026 10.7877 3.95982 10.7849 3.80438C10.7822 3.64894 10.7192 3.50063 10.6093 3.3907C10.4994 3.28077 10.3511 3.2178 10.1956 3.21506C10.0402 3.21232 9.88974 3.27002 9.776 3.376L7.2 5.952V4.2C7.2 4.04087 7.13679 3.88826 7.02426 3.77574C6.91174 3.66321 6.75913 3.6 6.6 3.6C6.44087 3.6 6.28826 3.66321 6.17574 3.77574C6.06321 3.88826 6 4.04087 6 4.2V7.4C6.00042 7.47975 6.01674 7.55862 6.048 7.632C6.07656 7.70442 6.11971 7.7702 6.17475 7.82524C6.2298 7.88029 6.29558 7.92344 6.368 7.952ZM1.4 8.80005H3.8C4.17066 8.80215 4.52553 8.95032 4.78763 9.21242C5.04973 9.47452 5.1979 9.82939 5.2 10.2V12.6C5.1979 12.9707 5.04973 13.3256 4.78763 13.5877C4.52553 13.8498 4.17066 13.9979 3.8 14H1.4C1.02934 13.9979 0.674468 13.8498 0.412371 13.5877C0.150274 13.3256 0.00210008 12.9707 0 12.6V10.2C0.00210008 9.82939 0.150274 9.47452 0.412371 9.21242C0.674468 8.95032 1.02934 8.80215 1.4 8.80005ZM3.94142 12.7415C3.97893 12.704 4 12.6531 4 12.6V10.2C4 10.147 3.97893 10.0961 3.94142 10.0586C3.90391 10.0211 3.85304 10 3.8 10H1.4C1.34696 10 1.29609 10.0211 1.25858 10.0586C1.22107 10.0961 1.2 10.147 1.2 10.2V12.6C1.2 12.6531 1.22107 12.704 1.25858 12.7415C1.29609 12.779 1.34696 12.8 1.4 12.8H3.8C3.85304 12.8 3.90391 12.779 3.94142 12.7415Z",fill:"currentColor"},null,-1)])),16)}ne.render=co;var re={name:"SpinnerIcon",extends:dt};function bo(e){return fo(e)||go(e)||mo(e)||po()}function po(){throw new TypeError(`Invalid attempt to spread non-iterable instance.
In order to be iterable, non-array objects must have a [Symbol.iterator]() method.`)}function mo(e,o){if(e){if(typeof e=="string")return yt(e,o);var n={}.toString.call(e).slice(8,-1);return n==="Object"&&e.constructor&&(n=e.constructor.name),n==="Map"||n==="Set"?Array.from(e):n==="Arguments"||/^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(n)?yt(e,o):void 0}}function go(e){if(typeof Symbol<"u"&&e[Symbol.iterator]!=null||e["@@iterator"]!=null)return Array.from(e)}function fo(e){if(Array.isArray(e))return yt(e)}function yt(e,o){(o==null||o>e.length)&&(o=e.length);for(var n=0,r=Array(o);n<o;n++)r[n]=e[n];return r}function ho(e,o,n,r,a,i){return S(),O("svg",k({width:"14",height:"14",viewBox:"0 0 14 14",fill:"none",xmlns:"http://www.w3.org/2000/svg"},e.pti()),bo(o[0]||(o[0]=[M("path",{d:"M6.99701 14C5.85441 13.999 4.72939 13.7186 3.72012 13.1832C2.71084 12.6478 1.84795 11.8737 1.20673 10.9284C0.565504 9.98305 0.165424 8.89526 0.041387 7.75989C-0.0826496 6.62453 0.073125 5.47607 0.495122 4.4147C0.917119 3.35333 1.59252 2.4113 2.46241 1.67077C3.33229 0.930247 4.37024 0.413729 5.4857 0.166275C6.60117 -0.0811796 7.76026 -0.0520535 8.86188 0.251112C9.9635 0.554278 10.9742 1.12227 11.8057 1.90555C11.915 2.01493 11.9764 2.16319 11.9764 2.31778C11.9764 2.47236 11.915 2.62062 11.8057 2.73C11.7521 2.78503 11.688 2.82877 11.6171 2.85864C11.5463 2.8885 11.4702 2.90389 11.3933 2.90389C11.3165 2.90389 11.2404 2.8885 11.1695 2.85864C11.0987 2.82877 11.0346 2.78503 10.9809 2.73C9.9998 1.81273 8.73246 1.26138 7.39226 1.16876C6.05206 1.07615 4.72086 1.44794 3.62279 2.22152C2.52471 2.99511 1.72683 4.12325 1.36345 5.41602C1.00008 6.70879 1.09342 8.08723 1.62775 9.31926C2.16209 10.5513 3.10478 11.5617 4.29713 12.1803C5.48947 12.7989 6.85865 12.988 8.17414 12.7157C9.48963 12.4435 10.6711 11.7264 11.5196 10.6854C12.3681 9.64432 12.8319 8.34282 12.8328 7C12.8328 6.84529 12.8943 6.69692 13.0038 6.58752C13.1132 6.47812 13.2616 6.41667 13.4164 6.41667C13.5712 6.41667 13.7196 6.47812 13.8291 6.58752C13.9385 6.69692 14 6.84529 14 7C14 8.85651 13.2622 10.637 11.9489 11.9497C10.6356 13.2625 8.85432 14 6.99701 14Z",fill:"currentColor"},null,-1)])),16)}re.render=ho;var vo=`
    .p-badge {
        display: inline-flex;
        border-radius: dt('badge.border.radius');
        align-items: center;
        justify-content: center;
        padding: dt('badge.padding');
        background: dt('badge.primary.background');
        color: dt('badge.primary.color');
        font-size: dt('badge.font.size');
        font-weight: dt('badge.font.weight');
        min-width: dt('badge.min.width');
        height: dt('badge.height');
    }

    .p-badge-dot {
        width: dt('badge.dot.size');
        min-width: dt('badge.dot.size');
        height: dt('badge.dot.size');
        border-radius: 50%;
        padding: 0;
    }

    .p-badge-circle {
        padding: 0;
        border-radius: 50%;
    }

    .p-badge-secondary {
        background: dt('badge.secondary.background');
        color: dt('badge.secondary.color');
    }

    .p-badge-success {
        background: dt('badge.success.background');
        color: dt('badge.success.color');
    }

    .p-badge-info {
        background: dt('badge.info.background');
        color: dt('badge.info.color');
    }

    .p-badge-warn {
        background: dt('badge.warn.background');
        color: dt('badge.warn.color');
    }

    .p-badge-danger {
        background: dt('badge.danger.background');
        color: dt('badge.danger.color');
    }

    .p-badge-contrast {
        background: dt('badge.contrast.background');
        color: dt('badge.contrast.color');
    }

    .p-badge-sm {
        font-size: dt('badge.sm.font.size');
        min-width: dt('badge.sm.min.width');
        height: dt('badge.sm.height');
    }

    .p-badge-lg {
        font-size: dt('badge.lg.font.size');
        min-width: dt('badge.lg.min.width');
        height: dt('badge.lg.height');
    }

    .p-badge-xl {
        font-size: dt('badge.xl.font.size');
        min-width: dt('badge.xl.min.width');
        height: dt('badge.xl.height');
    }
`,yo={root:function(e){var o=e.props,n=e.instance;return["p-badge p-component",{"p-badge-circle":it(o.value)&&String(o.value).length===1,"p-badge-dot":st(o.value)&&!n.$slots.default,"p-badge-sm":o.size==="small","p-badge-lg":o.size==="large","p-badge-xl":o.size==="xlarge","p-badge-info":o.severity==="info","p-badge-success":o.severity==="success","p-badge-warn":o.severity==="warn","p-badge-danger":o.severity==="danger","p-badge-secondary":o.severity==="secondary","p-badge-contrast":o.severity==="contrast"}]}},ko=w.extend({name:"badge",style:vo,classes:yo}),xo={name:"BaseBadge",extends:ut,props:{value:{type:[String,Number],default:null},severity:{type:String,default:null},size:{type:String,default:null}},style:ko,provide:function(){return{$pcBadge:this,$parentInstance:this}}};function W(e){"@babel/helpers - typeof";return W=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},W(e)}function Lt(e,o,n){return(o=So(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function So(e){var o=$o(e,"string");return W(o)=="symbol"?o:o+""}function $o(e,o){if(W(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(W(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var ie={name:"Badge",extends:xo,inheritAttrs:!1,computed:{dataP:function(){return R(Lt(Lt({circle:this.value!=null&&String(this.value).length===1,empty:this.value==null&&!this.$slots.default},this.severity,this.severity),this.size,this.size))}}},wo=["data-p"];function Co(e,o,n,r,a,i){return S(),O("span",k({class:e.cx("root"),"data-p":i.dataP},e.ptmi("root")),[_(e.$slots,"default",{},function(){return[Gt(at(e.value),1)]})],16,wo)}ie.render=Co;function q(e){"@babel/helpers - typeof";return q=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},q(e)}function jt(e,o){return To(e)||Oo(e,o)||Po(e,o)||_o()}function _o(){throw new TypeError(`Invalid attempt to destructure non-iterable instance.
In order to be iterable, non-array objects must have a [Symbol.iterator]() method.`)}function Po(e,o){if(e){if(typeof e=="string")return Et(e,o);var n={}.toString.call(e).slice(8,-1);return n==="Object"&&e.constructor&&(n=e.constructor.name),n==="Map"||n==="Set"?Array.from(e):n==="Arguments"||/^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(n)?Et(e,o):void 0}}function Et(e,o){(o==null||o>e.length)&&(o=e.length);for(var n=0,r=Array(o);n<o;n++)r[n]=e[n];return r}function Oo(e,o){var n=e==null?null:typeof Symbol<"u"&&e[Symbol.iterator]||e["@@iterator"];if(n!=null){var r,a,i,l,u=[],d=!0,s=!1;try{if(i=(n=n.call(e)).next,o!==0)for(;!(d=(r=i.call(n)).done)&&(u.push(r.value),u.length!==o);d=!0);}catch(c){s=!0,a=c}finally{try{if(!d&&n.return!=null&&(l=n.return(),Object(l)!==l))return}finally{if(s)throw a}}return u}}function To(e){if(Array.isArray(e))return e}function It(e,o){var n=Object.keys(e);if(Object.getOwnPropertySymbols){var r=Object.getOwnPropertySymbols(e);o&&(r=r.filter(function(a){return Object.getOwnPropertyDescriptor(e,a).enumerable})),n.push.apply(n,r)}return n}function v(e){for(var o=1;o<arguments.length;o++){var n=arguments[o]!=null?arguments[o]:{};o%2?It(Object(n),!0).forEach(function(r){kt(e,r,n[r])}):Object.getOwnPropertyDescriptors?Object.defineProperties(e,Object.getOwnPropertyDescriptors(n)):It(Object(n)).forEach(function(r){Object.defineProperty(e,r,Object.getOwnPropertyDescriptor(n,r))})}return e}function kt(e,o,n){return(o=Lo(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function Lo(e){var o=jo(e,"string");return q(o)=="symbol"?o:o+""}function jo(e,o){if(q(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(q(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var f={_getMeta:function(){return[St(arguments.length<=0?void 0:arguments[0])||arguments.length<=0?void 0:arguments[0],pt(St(arguments.length<=0?void 0:arguments[0])?arguments.length<=0?void 0:arguments[0]:arguments.length<=1?void 0:arguments[1])]},_getConfig:function(e,o){var n,r,a;return(n=(e==null||(r=e.instance)===null||r===void 0?void 0:r.$primevue)||(o==null||(a=o.ctx)===null||a===void 0||(a=a.appContext)===null||a===void 0||(a=a.config)===null||a===void 0||(a=a.globalProperties)===null||a===void 0?void 0:a.$primevue))===null||n===void 0?void 0:n.config},_getOptionValue:Ht,_getPTValue:function(){var e,o,n=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},r=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{},a=arguments.length>2&&arguments[2]!==void 0?arguments[2]:"",i=arguments.length>3&&arguments[3]!==void 0?arguments[3]:{},l=arguments.length>4&&arguments[4]!==void 0?arguments[4]:!0,u=function(){var $=f._getOptionValue.apply(f,arguments);return H($)||Ut($)?{class:$}:$},d=((e=n.binding)===null||e===void 0||(e=e.value)===null||e===void 0?void 0:e.ptOptions)||((o=n.$primevueConfig)===null||o===void 0?void 0:o.ptOptions)||{},s=d.mergeSections,c=s===void 0?!0:s,m=d.mergeProps,p=m===void 0?!1:m,g=l?f._useDefaultPT(n,n.defaultPT(),u,a,i):void 0,x=f._usePT(n,f._getPT(r,n.$name),u,a,v(v({},i),{},{global:g||{}})),C=f._getPTDatasets(n,a);return c||!c&&x?p?f._mergeProps(n,p,g,x,C):v(v(v({},g),x),C):v(v({},x),C)},_getPTDatasets:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:"",n="data-pc-";return v(v({},o==="root"&&kt({},"".concat(n,"name"),z(e.$name))),{},kt({},"".concat(n,"section"),z(o)))},_getPT:function(e){var o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:"",n=arguments.length>2?arguments[2]:void 0,r=function(a){var i,l=n?n(a):a,u=z(o);return(i=l?.[u])!==null&&i!==void 0?i:l};return e&&Object.hasOwn(e,"_usept")?{_usept:e._usept,originalValue:r(e.originalValue),value:r(e.value)}:r(e)},_usePT:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},o=arguments.length>1?arguments[1]:void 0,n=arguments.length>2?arguments[2]:void 0,r=arguments.length>3?arguments[3]:void 0,a=arguments.length>4?arguments[4]:void 0,i=function(x){return n(x,r,a)};if(o&&Object.hasOwn(o,"_usept")){var l,u=o._usept||((l=e.$primevueConfig)===null||l===void 0?void 0:l.ptOptions)||{},d=u.mergeSections,s=d===void 0?!0:d,c=u.mergeProps,m=c===void 0?!1:c,p=i(o.originalValue),g=i(o.value);return p===void 0&&g===void 0?void 0:H(g)?g:H(p)?p:s||!s&&g?m?f._mergeProps(e,m,p,g):v(v({},p),g):g}return i(o)},_useDefaultPT:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{},n=arguments.length>2?arguments[2]:void 0,r=arguments.length>3?arguments[3]:void 0,a=arguments.length>4?arguments[4]:void 0;return f._usePT(e,o,n,r,a)},_loadStyles:function(){var e,o=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},n=arguments.length>1?arguments[1]:void 0,r=arguments.length>2?arguments[2]:void 0,a=f._getConfig(n,r),i={nonce:a==null||(e=a.csp)===null||e===void 0?void 0:e.nonce};f._loadCoreStyles(o,i),f._loadThemeStyles(o,i),f._loadScopedThemeStyles(o,i),f._removeThemeListeners(o),o.$loadStyles=function(){return f._loadThemeStyles(o,i)},f._themeChangeListener(o.$loadStyles)},_loadCoreStyles:function(){var e,o,n=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},r=arguments.length>1?arguments[1]:void 0;if(!A.isStyleNameLoaded((e=n.$style)===null||e===void 0?void 0:e.name)&&(o=n.$style)!==null&&o!==void 0&&o.name){var a;w.loadCSS(r),(a=n.$style)===null||a===void 0||a.loadCSS(r),A.setLoadedStyleName(n.$style.name)}},_loadThemeStyles:function(){var e,o,n,r=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},a=arguments.length>1?arguments[1]:void 0;if(!(r!=null&&r.isUnstyled()||(r==null||(e=r.theme)===null||e===void 0?void 0:e.call(r))==="none")){if(!L.isStyleNameLoaded("common")){var i,l,u=((i=r.$style)===null||i===void 0||(l=i.getCommonTheme)===null||l===void 0?void 0:l.call(i))||{},d=u.primitive,s=u.semantic,c=u.global,m=u.style;w.load(d?.css,v({name:"primitive-variables"},a)),w.load(s?.css,v({name:"semantic-variables"},a)),w.load(c?.css,v({name:"global-variables"},a)),w.loadStyle(v({name:"global-style"},a),m),L.setLoadedStyleName("common")}if(!L.isStyleNameLoaded((o=r.$style)===null||o===void 0?void 0:o.name)&&(n=r.$style)!==null&&n!==void 0&&n.name){var p,g,x,C,$=((p=r.$style)===null||p===void 0||(g=p.getDirectiveTheme)===null||g===void 0?void 0:g.call(p))||{},b=$.css,y=$.style;(x=r.$style)===null||x===void 0||x.load(b,v({name:"".concat(r.$style.name,"-variables")},a)),(C=r.$style)===null||C===void 0||C.loadStyle(v({name:"".concat(r.$style.name,"-style")},a),y),L.setLoadedStyleName(r.$style.name)}if(!L.isStyleNameLoaded("layer-order")){var T,V,de=(T=r.$style)===null||T===void 0||(V=T.getLayerOrderThemeCSS)===null||V===void 0?void 0:V.call(T);w.load(de,v({name:"layer-order",first:!0},a)),L.setLoadedStyleName("layer-order")}}},_loadScopedThemeStyles:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},o=arguments.length>1?arguments[1]:void 0,n=e.preset();if(n&&e.$attrSelector){var r,a,i,l=((r=e.$style)===null||r===void 0||(a=r.getPresetTheme)===null||a===void 0?void 0:a.call(r,n,"[".concat(e.$attrSelector,"]")))||{},u=l.css,d=(i=e.$style)===null||i===void 0?void 0:i.load(u,v({name:"".concat(e.$attrSelector,"-").concat(e.$style.name)},o));e.scopedStyleEl=d.el}},_themeChangeListener:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:function(){};A.clearLoadedStyleNames(),I.on("theme:change",e)},_removeThemeListeners:function(){var e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{};I.off("theme:change",e.$loadStyles),e.$loadStyles=void 0},_hook:function(e,o,n,r,a,i){var l,u,d="on".concat(me(o)),s=f._getConfig(r,a),c=n?.$instance,m=f._usePT(c,f._getPT(r==null||(l=r.value)===null||l===void 0?void 0:l.pt,e),f._getOptionValue,"hooks.".concat(d)),p=f._useDefaultPT(c,s==null||(u=s.pt)===null||u===void 0||(u=u.directives)===null||u===void 0?void 0:u[e],f._getOptionValue,"hooks.".concat(d)),g={el:n,binding:r,vnode:a,prevVnode:i};m?.(c,g),p?.(c,g)},_mergeProps:function(){for(var e=arguments.length>1?arguments[1]:void 0,o=arguments.length,n=new Array(o>2?o-2:0),r=2;r<o;r++)n[r-2]=arguments[r];return Ft(e)?e.apply(void 0,n):k.apply(void 0,n)},_extend:function(e){var o=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{},n=function(i,l,u,d,s){var c,m,p,g;l._$instances=l._$instances||{};var x=f._getConfig(u,d),C=l._$instances[e]||{},$=st(C)?v(v({},o),o?.methods):{};l._$instances[e]=v(v({},C),{},{$name:e,$host:l,$binding:u,$modifiers:u?.modifiers,$value:u?.value,$el:C.$el||l||void 0,$style:v({classes:void 0,inlineStyles:void 0,load:function(){},loadCSS:function(){},loadStyle:function(){}},o?.style),$primevueConfig:x,$attrSelector:(c=l.$pd)===null||c===void 0||(c=c[e])===null||c===void 0?void 0:c.attrSelector,defaultPT:function(){return f._getPT(x?.pt,void 0,function(b){var y;return b==null||(y=b.directives)===null||y===void 0?void 0:y[e]})},isUnstyled:function(){var b,y;return((b=l._$instances[e])===null||b===void 0||(b=b.$binding)===null||b===void 0||(b=b.value)===null||b===void 0?void 0:b.unstyled)!==void 0?(y=l._$instances[e])===null||y===void 0||(y=y.$binding)===null||y===void 0||(y=y.value)===null||y===void 0?void 0:y.unstyled:x?.unstyled},theme:function(){var b;return(b=l._$instances[e])===null||b===void 0||(b=b.$primevueConfig)===null||b===void 0?void 0:b.theme},preset:function(){var b;return(b=l._$instances[e])===null||b===void 0||(b=b.$binding)===null||b===void 0||(b=b.value)===null||b===void 0?void 0:b.dt},ptm:function(){var b,y=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"",T=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{};return f._getPTValue(l._$instances[e],(b=l._$instances[e])===null||b===void 0||(b=b.$binding)===null||b===void 0||(b=b.value)===null||b===void 0?void 0:b.pt,y,v({},T))},ptmo:function(){var b=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{},y=arguments.length>1&&arguments[1]!==void 0?arguments[1]:"",T=arguments.length>2&&arguments[2]!==void 0?arguments[2]:{};return f._getPTValue(l._$instances[e],b,y,T,!1)},cx:function(){var b,y,T=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"",V=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{};return(b=l._$instances[e])!==null&&b!==void 0&&b.isUnstyled()?void 0:f._getOptionValue((y=l._$instances[e])===null||y===void 0||(y=y.$style)===null||y===void 0?void 0:y.classes,T,v({},V))},sx:function(){var b,y=arguments.length>0&&arguments[0]!==void 0?arguments[0]:"",T=arguments.length>1&&arguments[1]!==void 0?arguments[1]:!0,V=arguments.length>2&&arguments[2]!==void 0?arguments[2]:{};return T?f._getOptionValue((b=l._$instances[e])===null||b===void 0||(b=b.$style)===null||b===void 0?void 0:b.inlineStyles,y,v({},V)):void 0}},$),l.$instance=l._$instances[e],(m=(p=l.$instance)[i])===null||m===void 0||m.call(p,l,u,d,s),l["$".concat(e)]=l.$instance,f._hook(e,i,l,u,d,s),l.$pd||(l.$pd={}),l.$pd[e]=v(v({},(g=l.$pd)===null||g===void 0?void 0:g[e]),{},{name:e,instance:l._$instances[e]})},r=function(i){var l,u,d,s=i._$instances[e],c=s?.watch,m=function(g){var x,C=g.newValue,$=g.oldValue;return c==null||(x=c.config)===null||x===void 0?void 0:x.call(s,C,$)},p=function(g){var x,C=g.newValue,$=g.oldValue;return c==null||(x=c["config.ripple"])===null||x===void 0?void 0:x.call(s,C,$)};s.$watchersCallback={config:m,"config.ripple":p},c==null||(l=c.config)===null||l===void 0||l.call(s,s?.$primevueConfig),nt.on("config:change",m),c==null||(u=c["config.ripple"])===null||u===void 0||u.call(s,s==null||(d=s.$primevueConfig)===null||d===void 0?void 0:d.ripple),nt.on("config:ripple:change",p)},a=function(i){var l=i._$instances[e].$watchersCallback;l&&(nt.off("config:change",l.config),nt.off("config:ripple:change",l["config.ripple"]),i._$instances[e].$watchersCallback=void 0)};return{created:function(i,l,u,d){i.$pd||(i.$pd={}),i.$pd[e]={name:e,attrSelector:ze("pd")},n("created",i,l,u,d)},beforeMount:function(i,l,u,d){var s;f._loadStyles((s=i.$pd[e])===null||s===void 0?void 0:s.instance,l,u),n("beforeMount",i,l,u,d),r(i)},mounted:function(i,l,u,d){var s;f._loadStyles((s=i.$pd[e])===null||s===void 0?void 0:s.instance,l,u),n("mounted",i,l,u,d)},beforeUpdate:function(i,l,u,d){n("beforeUpdate",i,l,u,d)},updated:function(i,l,u,d){var s;f._loadStyles((s=i.$pd[e])===null||s===void 0?void 0:s.instance,l,u),n("updated",i,l,u,d)},beforeUnmount:function(i,l,u,d){var s;a(i),f._removeThemeListeners((s=i.$pd[e])===null||s===void 0?void 0:s.instance),n("beforeUnmount",i,l,u,d)},unmounted:function(i,l,u,d){var s;(s=i.$pd[e])===null||s===void 0||(s=s.instance)===null||s===void 0||(s=s.scopedStyleEl)===null||s===void 0||(s=s.value)===null||s===void 0||s.remove(),n("unmounted",i,l,u,d)}}},extend:function(){var e=f._getMeta.apply(f,arguments),o=jt(e,2),n=o[0],r=o[1];return v({extend:function(){var a=f._getMeta.apply(f,arguments),i=jt(a,2),l=i[0],u=i[1];return f.extend(l,v(v(v({},r),r?.methods),u))}},f._extend(n,r))}},Eo=`
    .p-ink {
        display: block;
        position: absolute;
        background: dt('ripple.background');
        border-radius: 100%;
        transform: scale(0);
        pointer-events: none;
    }

    .p-ink-active {
        animation: ripple 0.4s linear;
    }

    @keyframes ripple {
        100% {
            opacity: 0;
            transform: scale(2.5);
        }
    }
`,Io={root:"p-ink"},zo=w.extend({name:"ripple-directive",style:Eo,classes:Io}),Ao=f.extend({style:zo});function J(e){"@babel/helpers - typeof";return J=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},J(e)}function Do(e){return No(e)||Vo(e)||Mo(e)||Bo()}function Bo(){throw new TypeError(`Invalid attempt to spread non-iterable instance.
In order to be iterable, non-array objects must have a [Symbol.iterator]() method.`)}function Mo(e,o){if(e){if(typeof e=="string")return xt(e,o);var n={}.toString.call(e).slice(8,-1);return n==="Object"&&e.constructor&&(n=e.constructor.name),n==="Map"||n==="Set"?Array.from(e):n==="Arguments"||/^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(n)?xt(e,o):void 0}}function Vo(e){if(typeof Symbol<"u"&&e[Symbol.iterator]!=null||e["@@iterator"]!=null)return Array.from(e)}function No(e){if(Array.isArray(e))return xt(e)}function xt(e,o){(o==null||o>e.length)&&(o=e.length);for(var n=0,r=Array(o);n<o;n++)r[n]=e[n];return r}function zt(e,o,n){return(o=Uo(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function Uo(e){var o=Ho(e,"string");return J(o)=="symbol"?o:o+""}function Ho(e,o){if(J(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(J(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var ae=Ao.extend("ripple",{watch:{"config.ripple":function(e){e?(this.createRipple(this.$host),this.bindEvents(this.$host),this.$host.setAttribute("data-pd-ripple",!0),this.$host.style.overflow="hidden",this.$host.style.position="relative"):(this.remove(this.$host),this.$host.removeAttribute("data-pd-ripple"))}},unmounted:function(e){this.remove(e)},timeout:void 0,methods:{bindEvents:function(e){e.addEventListener("mousedown",this.onMouseDown.bind(this))},unbindEvents:function(e){e.removeEventListener("mousedown",this.onMouseDown.bind(this))},createRipple:function(e){var o=this.getInk(e);o||(o=Xt("span",zt(zt({role:"presentation","aria-hidden":!0,"data-p-ink":!0,"data-p-ink-active":!1,class:!this.isUnstyled()&&this.cx("root"),onAnimationEnd:this.onAnimationEnd.bind(this)},this.$attrSelector,""),"p-bind",this.ptm("root"))),e.appendChild(o),this.$el=o)},remove:function(e){var o=this.getInk(e);o&&(this.$host.style.overflow="",this.$host.style.position="",this.unbindEvents(e),o.removeEventListener("animationend",this.onAnimationEnd),o.remove())},onMouseDown:function(e){var o=this,n=e.currentTarget,r=this.getInk(n);if(!(!r||getComputedStyle(r,null).display==="none")){if(!this.isUnstyled()&&ct(r,"p-ink-active"),r.setAttribute("data-p-ink-active","false"),!$t(r)&&!wt(r)){var a=Math.max(Rt(n),Zt(n));r.style.height=a+"px",r.style.width=a+"px"}var i=fe(n),l=e.pageX-i.left+document.body.scrollTop-wt(r)/2,u=e.pageY-i.top+document.body.scrollLeft-$t(r)/2;r.style.top=u+"px",r.style.left=l+"px",!this.isUnstyled()&&Kt(r,"p-ink-active"),r.setAttribute("data-p-ink-active","true"),this.timeout=setTimeout(function(){r&&(!o.isUnstyled()&&ct(r,"p-ink-active"),r.setAttribute("data-p-ink-active","false"))},401)}},onAnimationEnd:function(e){this.timeout&&clearTimeout(this.timeout),!this.isUnstyled()&&ct(e.currentTarget,"p-ink-active"),e.currentTarget.setAttribute("data-p-ink-active","false")},getInk:function(e){return e&&e.children?Do(e.children).find(function(o){return ge(o,"data-pc-name")==="ripple"}):void 0}}}),Fo=`
    .p-button {
        display: inline-flex;
        cursor: pointer;
        user-select: none;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        position: relative;
        color: dt('button.primary.color');
        background: dt('button.primary.background');
        border: 1px solid dt('button.primary.border.color');
        padding: dt('button.padding.y') dt('button.padding.x');
        font-size: 1rem;
        font-family: inherit;
        font-feature-settings: inherit;
        transition:
            background dt('button.transition.duration'),
            color dt('button.transition.duration'),
            border-color dt('button.transition.duration'),
            outline-color dt('button.transition.duration'),
            box-shadow dt('button.transition.duration');
        border-radius: dt('button.border.radius');
        outline-color: transparent;
        gap: dt('button.gap');
    }

    .p-button:disabled {
        cursor: default;
    }

    .p-button-icon-right {
        order: 1;
    }

    .p-button-icon-right:dir(rtl) {
        order: -1;
    }

    .p-button:not(.p-button-vertical) .p-button-icon:not(.p-button-icon-right):dir(rtl) {
        order: 1;
    }

    .p-button-icon-bottom {
        order: 2;
    }

    .p-button-icon-only {
        width: dt('button.icon.only.width');
        padding-inline-start: 0;
        padding-inline-end: 0;
        gap: 0;
    }

    .p-button-icon-only.p-button-rounded {
        border-radius: 50%;
        height: dt('button.icon.only.width');
    }

    .p-button-icon-only .p-button-label {
        visibility: hidden;
        width: 0;
    }

    .p-button-icon-only::after {
        content: " ";
        visibility: hidden;
        width: 0;
    }

    .p-button-sm {
        font-size: dt('button.sm.font.size');
        padding: dt('button.sm.padding.y') dt('button.sm.padding.x');
    }

    .p-button-sm .p-button-icon {
        font-size: dt('button.sm.font.size');
    }

    .p-button-sm.p-button-icon-only {
        width: dt('button.sm.icon.only.width');
    }

    .p-button-sm.p-button-icon-only.p-button-rounded {
        height: dt('button.sm.icon.only.width');
    }

    .p-button-lg {
        font-size: dt('button.lg.font.size');
        padding: dt('button.lg.padding.y') dt('button.lg.padding.x');
    }

    .p-button-lg .p-button-icon {
        font-size: dt('button.lg.font.size');
    }

    .p-button-lg.p-button-icon-only {
        width: dt('button.lg.icon.only.width');
    }

    .p-button-lg.p-button-icon-only.p-button-rounded {
        height: dt('button.lg.icon.only.width');
    }

    .p-button-vertical {
        flex-direction: column;
    }

    .p-button-label {
        font-weight: dt('button.label.font.weight');
    }

    .p-button-fluid {
        width: 100%;
    }

    .p-button-fluid.p-button-icon-only {
        width: dt('button.icon.only.width');
    }

    .p-button:not(:disabled):hover {
        background: dt('button.primary.hover.background');
        border: 1px solid dt('button.primary.hover.border.color');
        color: dt('button.primary.hover.color');
    }

    .p-button:not(:disabled):active {
        background: dt('button.primary.active.background');
        border: 1px solid dt('button.primary.active.border.color');
        color: dt('button.primary.active.color');
    }

    .p-button:focus-visible {
        box-shadow: dt('button.primary.focus.ring.shadow');
        outline: dt('button.focus.ring.width') dt('button.focus.ring.style') dt('button.primary.focus.ring.color');
        outline-offset: dt('button.focus.ring.offset');
    }

    .p-button .p-badge {
        min-width: dt('button.badge.size');
        height: dt('button.badge.size');
        line-height: dt('button.badge.size');
    }

    .p-button-raised {
        box-shadow: dt('button.raised.shadow');
    }

    .p-button-rounded {
        border-radius: dt('button.rounded.border.radius');
    }

    .p-button-secondary {
        background: dt('button.secondary.background');
        border: 1px solid dt('button.secondary.border.color');
        color: dt('button.secondary.color');
    }

    .p-button-secondary:not(:disabled):hover {
        background: dt('button.secondary.hover.background');
        border: 1px solid dt('button.secondary.hover.border.color');
        color: dt('button.secondary.hover.color');
    }

    .p-button-secondary:not(:disabled):active {
        background: dt('button.secondary.active.background');
        border: 1px solid dt('button.secondary.active.border.color');
        color: dt('button.secondary.active.color');
    }

    .p-button-secondary:focus-visible {
        outline-color: dt('button.secondary.focus.ring.color');
        box-shadow: dt('button.secondary.focus.ring.shadow');
    }

    .p-button-success {
        background: dt('button.success.background');
        border: 1px solid dt('button.success.border.color');
        color: dt('button.success.color');
    }

    .p-button-success:not(:disabled):hover {
        background: dt('button.success.hover.background');
        border: 1px solid dt('button.success.hover.border.color');
        color: dt('button.success.hover.color');
    }

    .p-button-success:not(:disabled):active {
        background: dt('button.success.active.background');
        border: 1px solid dt('button.success.active.border.color');
        color: dt('button.success.active.color');
    }

    .p-button-success:focus-visible {
        outline-color: dt('button.success.focus.ring.color');
        box-shadow: dt('button.success.focus.ring.shadow');
    }

    .p-button-info {
        background: dt('button.info.background');
        border: 1px solid dt('button.info.border.color');
        color: dt('button.info.color');
    }

    .p-button-info:not(:disabled):hover {
        background: dt('button.info.hover.background');
        border: 1px solid dt('button.info.hover.border.color');
        color: dt('button.info.hover.color');
    }

    .p-button-info:not(:disabled):active {
        background: dt('button.info.active.background');
        border: 1px solid dt('button.info.active.border.color');
        color: dt('button.info.active.color');
    }

    .p-button-info:focus-visible {
        outline-color: dt('button.info.focus.ring.color');
        box-shadow: dt('button.info.focus.ring.shadow');
    }

    .p-button-warn {
        background: dt('button.warn.background');
        border: 1px solid dt('button.warn.border.color');
        color: dt('button.warn.color');
    }

    .p-button-warn:not(:disabled):hover {
        background: dt('button.warn.hover.background');
        border: 1px solid dt('button.warn.hover.border.color');
        color: dt('button.warn.hover.color');
    }

    .p-button-warn:not(:disabled):active {
        background: dt('button.warn.active.background');
        border: 1px solid dt('button.warn.active.border.color');
        color: dt('button.warn.active.color');
    }

    .p-button-warn:focus-visible {
        outline-color: dt('button.warn.focus.ring.color');
        box-shadow: dt('button.warn.focus.ring.shadow');
    }

    .p-button-help {
        background: dt('button.help.background');
        border: 1px solid dt('button.help.border.color');
        color: dt('button.help.color');
    }

    .p-button-help:not(:disabled):hover {
        background: dt('button.help.hover.background');
        border: 1px solid dt('button.help.hover.border.color');
        color: dt('button.help.hover.color');
    }

    .p-button-help:not(:disabled):active {
        background: dt('button.help.active.background');
        border: 1px solid dt('button.help.active.border.color');
        color: dt('button.help.active.color');
    }

    .p-button-help:focus-visible {
        outline-color: dt('button.help.focus.ring.color');
        box-shadow: dt('button.help.focus.ring.shadow');
    }

    .p-button-danger {
        background: dt('button.danger.background');
        border: 1px solid dt('button.danger.border.color');
        color: dt('button.danger.color');
    }

    .p-button-danger:not(:disabled):hover {
        background: dt('button.danger.hover.background');
        border: 1px solid dt('button.danger.hover.border.color');
        color: dt('button.danger.hover.color');
    }

    .p-button-danger:not(:disabled):active {
        background: dt('button.danger.active.background');
        border: 1px solid dt('button.danger.active.border.color');
        color: dt('button.danger.active.color');
    }

    .p-button-danger:focus-visible {
        outline-color: dt('button.danger.focus.ring.color');
        box-shadow: dt('button.danger.focus.ring.shadow');
    }

    .p-button-contrast {
        background: dt('button.contrast.background');
        border: 1px solid dt('button.contrast.border.color');
        color: dt('button.contrast.color');
    }

    .p-button-contrast:not(:disabled):hover {
        background: dt('button.contrast.hover.background');
        border: 1px solid dt('button.contrast.hover.border.color');
        color: dt('button.contrast.hover.color');
    }

    .p-button-contrast:not(:disabled):active {
        background: dt('button.contrast.active.background');
        border: 1px solid dt('button.contrast.active.border.color');
        color: dt('button.contrast.active.color');
    }

    .p-button-contrast:focus-visible {
        outline-color: dt('button.contrast.focus.ring.color');
        box-shadow: dt('button.contrast.focus.ring.shadow');
    }

    .p-button-outlined {
        background: transparent;
        border-color: dt('button.outlined.primary.border.color');
        color: dt('button.outlined.primary.color');
    }

    .p-button-outlined:not(:disabled):hover {
        background: dt('button.outlined.primary.hover.background');
        border-color: dt('button.outlined.primary.border.color');
        color: dt('button.outlined.primary.color');
    }

    .p-button-outlined:not(:disabled):active {
        background: dt('button.outlined.primary.active.background');
        border-color: dt('button.outlined.primary.border.color');
        color: dt('button.outlined.primary.color');
    }

    .p-button-outlined.p-button-secondary {
        border-color: dt('button.outlined.secondary.border.color');
        color: dt('button.outlined.secondary.color');
    }

    .p-button-outlined.p-button-secondary:not(:disabled):hover {
        background: dt('button.outlined.secondary.hover.background');
        border-color: dt('button.outlined.secondary.border.color');
        color: dt('button.outlined.secondary.color');
    }

    .p-button-outlined.p-button-secondary:not(:disabled):active {
        background: dt('button.outlined.secondary.active.background');
        border-color: dt('button.outlined.secondary.border.color');
        color: dt('button.outlined.secondary.color');
    }

    .p-button-outlined.p-button-success {
        border-color: dt('button.outlined.success.border.color');
        color: dt('button.outlined.success.color');
    }

    .p-button-outlined.p-button-success:not(:disabled):hover {
        background: dt('button.outlined.success.hover.background');
        border-color: dt('button.outlined.success.border.color');
        color: dt('button.outlined.success.color');
    }

    .p-button-outlined.p-button-success:not(:disabled):active {
        background: dt('button.outlined.success.active.background');
        border-color: dt('button.outlined.success.border.color');
        color: dt('button.outlined.success.color');
    }

    .p-button-outlined.p-button-info {
        border-color: dt('button.outlined.info.border.color');
        color: dt('button.outlined.info.color');
    }

    .p-button-outlined.p-button-info:not(:disabled):hover {
        background: dt('button.outlined.info.hover.background');
        border-color: dt('button.outlined.info.border.color');
        color: dt('button.outlined.info.color');
    }

    .p-button-outlined.p-button-info:not(:disabled):active {
        background: dt('button.outlined.info.active.background');
        border-color: dt('button.outlined.info.border.color');
        color: dt('button.outlined.info.color');
    }

    .p-button-outlined.p-button-warn {
        border-color: dt('button.outlined.warn.border.color');
        color: dt('button.outlined.warn.color');
    }

    .p-button-outlined.p-button-warn:not(:disabled):hover {
        background: dt('button.outlined.warn.hover.background');
        border-color: dt('button.outlined.warn.border.color');
        color: dt('button.outlined.warn.color');
    }

    .p-button-outlined.p-button-warn:not(:disabled):active {
        background: dt('button.outlined.warn.active.background');
        border-color: dt('button.outlined.warn.border.color');
        color: dt('button.outlined.warn.color');
    }

    .p-button-outlined.p-button-help {
        border-color: dt('button.outlined.help.border.color');
        color: dt('button.outlined.help.color');
    }

    .p-button-outlined.p-button-help:not(:disabled):hover {
        background: dt('button.outlined.help.hover.background');
        border-color: dt('button.outlined.help.border.color');
        color: dt('button.outlined.help.color');
    }

    .p-button-outlined.p-button-help:not(:disabled):active {
        background: dt('button.outlined.help.active.background');
        border-color: dt('button.outlined.help.border.color');
        color: dt('button.outlined.help.color');
    }

    .p-button-outlined.p-button-danger {
        border-color: dt('button.outlined.danger.border.color');
        color: dt('button.outlined.danger.color');
    }

    .p-button-outlined.p-button-danger:not(:disabled):hover {
        background: dt('button.outlined.danger.hover.background');
        border-color: dt('button.outlined.danger.border.color');
        color: dt('button.outlined.danger.color');
    }

    .p-button-outlined.p-button-danger:not(:disabled):active {
        background: dt('button.outlined.danger.active.background');
        border-color: dt('button.outlined.danger.border.color');
        color: dt('button.outlined.danger.color');
    }

    .p-button-outlined.p-button-contrast {
        border-color: dt('button.outlined.contrast.border.color');
        color: dt('button.outlined.contrast.color');
    }

    .p-button-outlined.p-button-contrast:not(:disabled):hover {
        background: dt('button.outlined.contrast.hover.background');
        border-color: dt('button.outlined.contrast.border.color');
        color: dt('button.outlined.contrast.color');
    }

    .p-button-outlined.p-button-contrast:not(:disabled):active {
        background: dt('button.outlined.contrast.active.background');
        border-color: dt('button.outlined.contrast.border.color');
        color: dt('button.outlined.contrast.color');
    }

    .p-button-outlined.p-button-plain {
        border-color: dt('button.outlined.plain.border.color');
        color: dt('button.outlined.plain.color');
    }

    .p-button-outlined.p-button-plain:not(:disabled):hover {
        background: dt('button.outlined.plain.hover.background');
        border-color: dt('button.outlined.plain.border.color');
        color: dt('button.outlined.plain.color');
    }

    .p-button-outlined.p-button-plain:not(:disabled):active {
        background: dt('button.outlined.plain.active.background');
        border-color: dt('button.outlined.plain.border.color');
        color: dt('button.outlined.plain.color');
    }

    .p-button-text {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.primary.color');
    }

    .p-button-text:not(:disabled):hover {
        background: dt('button.text.primary.hover.background');
        border-color: transparent;
        color: dt('button.text.primary.color');
    }

    .p-button-text:not(:disabled):active {
        background: dt('button.text.primary.active.background');
        border-color: transparent;
        color: dt('button.text.primary.color');
    }

    .p-button-text.p-button-secondary {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.secondary.color');
    }

    .p-button-text.p-button-secondary:not(:disabled):hover {
        background: dt('button.text.secondary.hover.background');
        border-color: transparent;
        color: dt('button.text.secondary.color');
    }

    .p-button-text.p-button-secondary:not(:disabled):active {
        background: dt('button.text.secondary.active.background');
        border-color: transparent;
        color: dt('button.text.secondary.color');
    }

    .p-button-text.p-button-success {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.success.color');
    }

    .p-button-text.p-button-success:not(:disabled):hover {
        background: dt('button.text.success.hover.background');
        border-color: transparent;
        color: dt('button.text.success.color');
    }

    .p-button-text.p-button-success:not(:disabled):active {
        background: dt('button.text.success.active.background');
        border-color: transparent;
        color: dt('button.text.success.color');
    }

    .p-button-text.p-button-info {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.info.color');
    }

    .p-button-text.p-button-info:not(:disabled):hover {
        background: dt('button.text.info.hover.background');
        border-color: transparent;
        color: dt('button.text.info.color');
    }

    .p-button-text.p-button-info:not(:disabled):active {
        background: dt('button.text.info.active.background');
        border-color: transparent;
        color: dt('button.text.info.color');
    }

    .p-button-text.p-button-warn {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.warn.color');
    }

    .p-button-text.p-button-warn:not(:disabled):hover {
        background: dt('button.text.warn.hover.background');
        border-color: transparent;
        color: dt('button.text.warn.color');
    }

    .p-button-text.p-button-warn:not(:disabled):active {
        background: dt('button.text.warn.active.background');
        border-color: transparent;
        color: dt('button.text.warn.color');
    }

    .p-button-text.p-button-help {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.help.color');
    }

    .p-button-text.p-button-help:not(:disabled):hover {
        background: dt('button.text.help.hover.background');
        border-color: transparent;
        color: dt('button.text.help.color');
    }

    .p-button-text.p-button-help:not(:disabled):active {
        background: dt('button.text.help.active.background');
        border-color: transparent;
        color: dt('button.text.help.color');
    }

    .p-button-text.p-button-danger {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.danger.color');
    }

    .p-button-text.p-button-danger:not(:disabled):hover {
        background: dt('button.text.danger.hover.background');
        border-color: transparent;
        color: dt('button.text.danger.color');
    }

    .p-button-text.p-button-danger:not(:disabled):active {
        background: dt('button.text.danger.active.background');
        border-color: transparent;
        color: dt('button.text.danger.color');
    }

    .p-button-text.p-button-contrast {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.contrast.color');
    }

    .p-button-text.p-button-contrast:not(:disabled):hover {
        background: dt('button.text.contrast.hover.background');
        border-color: transparent;
        color: dt('button.text.contrast.color');
    }

    .p-button-text.p-button-contrast:not(:disabled):active {
        background: dt('button.text.contrast.active.background');
        border-color: transparent;
        color: dt('button.text.contrast.color');
    }

    .p-button-text.p-button-plain {
        background: transparent;
        border-color: transparent;
        color: dt('button.text.plain.color');
    }

    .p-button-text.p-button-plain:not(:disabled):hover {
        background: dt('button.text.plain.hover.background');
        border-color: transparent;
        color: dt('button.text.plain.color');
    }

    .p-button-text.p-button-plain:not(:disabled):active {
        background: dt('button.text.plain.active.background');
        border-color: transparent;
        color: dt('button.text.plain.color');
    }

    .p-button-link {
        background: transparent;
        border-color: transparent;
        color: dt('button.link.color');
    }

    .p-button-link:not(:disabled):hover {
        background: transparent;
        border-color: transparent;
        color: dt('button.link.hover.color');
    }

    .p-button-link:not(:disabled):hover .p-button-label {
        text-decoration: underline;
    }

    .p-button-link:not(:disabled):active {
        background: transparent;
        border-color: transparent;
        color: dt('button.link.active.color');
    }
`;function Q(e){"@babel/helpers - typeof";return Q=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},Q(e)}function E(e,o,n){return(o=Ro(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function Ro(e){var o=Zo(e,"string");return Q(o)=="symbol"?o:o+""}function Zo(e,o){if(Q(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(Q(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var Ko={root:function(e){var o=e.instance,n=e.props;return["p-button p-component",E(E(E(E(E(E(E(E(E({"p-button-icon-only":o.hasIcon&&!n.label&&!n.badge,"p-button-vertical":(n.iconPos==="top"||n.iconPos==="bottom")&&n.label,"p-button-loading":n.loading,"p-button-link":n.link||n.variant==="link"},"p-button-".concat(n.severity),n.severity),"p-button-raised",n.raised),"p-button-rounded",n.rounded),"p-button-text",n.text||n.variant==="text"),"p-button-outlined",n.outlined||n.variant==="outlined"),"p-button-sm",n.size==="small"),"p-button-lg",n.size==="large"),"p-button-plain",n.plain),"p-button-fluid",o.hasFluid)]},loadingIcon:"p-button-loading-icon",icon:function(e){var o=e.props;return["p-button-icon",E({},"p-button-icon-".concat(o.iconPos),o.label)]},label:"p-button-label"},Xo=w.extend({name:"button",style:Fo,classes:Ko}),Yo={name:"BaseButton",extends:ut,props:{label:{type:String,default:null},icon:{type:String,default:null},iconPos:{type:String,default:"left"},iconClass:{type:[String,Object],default:null},badge:{type:String,default:null},badgeClass:{type:[String,Object],default:null},badgeSeverity:{type:String,default:"secondary"},loading:{type:Boolean,default:!1},loadingIcon:{type:String,default:void 0},as:{type:[String,Object],default:"BUTTON"},asChild:{type:Boolean,default:!1},link:{type:Boolean,default:!1},severity:{type:String,default:null},raised:{type:Boolean,default:!1},rounded:{type:Boolean,default:!1},text:{type:Boolean,default:!1},outlined:{type:Boolean,default:!1},size:{type:String,default:null},variant:{type:String,default:null},plain:{type:Boolean,default:!1},fluid:{type:Boolean,default:null}},style:Xo,provide:function(){return{$pcButton:this,$parentInstance:this}}};function tt(e){"@babel/helpers - typeof";return tt=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},tt(e)}function P(e,o,n){return(o=Go(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function Go(e){var o=Wo(e,"string");return tt(o)=="symbol"?o:o+""}function Wo(e,o){if(tt(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(tt(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var le={name:"Button",extends:Yo,inheritAttrs:!1,inject:{$pcFluid:{default:null}},methods:{getPTOptions:function(e){var o=e==="root"?this.ptmi:this.ptm;return o(e,{context:{disabled:this.disabled}})}},computed:{disabled:function(){return this.$attrs.disabled||this.$attrs.disabled===""||this.loading},defaultAriaLabel:function(){return this.label?this.label+(this.badge?" "+this.badge:""):this.$attrs.ariaLabel},hasIcon:function(){return this.icon||this.$slots.icon},attrs:function(){return k(this.asAttrs,this.a11yAttrs,this.getPTOptions("root"))},asAttrs:function(){return this.as==="BUTTON"?{type:"button",disabled:this.disabled}:void 0},a11yAttrs:function(){return{"aria-label":this.defaultAriaLabel,"data-pc-name":"button","data-p-disabled":this.disabled,"data-p-severity":this.severity}},hasFluid:function(){return st(this.fluid)?!!this.$pcFluid:this.fluid},dataP:function(){return R(P(P(P(P(P(P(P(P(P(P({},this.size,this.size),"icon-only",this.hasIcon&&!this.label&&!this.badge),"loading",this.loading),"fluid",this.hasFluid),"rounded",this.rounded),"raised",this.raised),"outlined",this.outlined||this.variant==="outlined"),"text",this.text||this.variant==="text"),"link",this.link||this.variant==="link"),"vertical",(this.iconPos==="top"||this.iconPos==="bottom")&&this.label))},dataIconP:function(){return R(P(P({},this.iconPos,this.iconPos),this.size,this.size))},dataLabelP:function(){return R(P(P({},this.size,this.size),"icon-only",this.hasIcon&&!this.label&&!this.badge))}},components:{SpinnerIcon:re,Badge:ie},directives:{ripple:ae}},qo=["data-p"],Jo=["data-p"];function Qo(e,o,n,r,a,i){var l=D("SpinnerIcon"),u=D("Badge"),d=Wt("ripple");return e.asChild?_(e.$slots,"default",{key:1,class:lt(e.cx("root")),a11yAttrs:i.a11yAttrs}):qt((S(),B(mt(e.as),k({key:0,class:e.cx("root"),"data-p":i.dataP},i.attrs),{default:N(function(){return[_(e.$slots,"default",{},function(){return[e.loading?_(e.$slots,"loadingicon",k({key:0,class:[e.cx("loadingIcon"),e.cx("icon")]},e.ptm("loadingIcon")),function(){return[e.loadingIcon?(S(),O("span",k({key:0,class:[e.cx("loadingIcon"),e.cx("icon"),e.loadingIcon]},e.ptm("loadingIcon")),null,16)):(S(),B(l,k({key:1,class:[e.cx("loadingIcon"),e.cx("icon")],spin:""},e.ptm("loadingIcon")),null,16,["class"]))]}):_(e.$slots,"icon",k({key:1,class:[e.cx("icon")]},e.ptm("icon")),function(){return[e.icon?(S(),O("span",k({key:0,class:[e.cx("icon"),e.icon,e.iconClass],"data-p":i.dataIconP},e.ptm("icon")),null,16,qo)):j("",!0)]}),e.label?(S(),O("span",k({key:2,class:e.cx("label")},e.ptm("label"),{"data-p":i.dataLabelP}),at(e.label),17,Jo)):j("",!0),e.badge?(S(),B(u,{key:3,value:e.badge,class:lt(e.badgeClass),severity:e.badgeSeverity,unstyled:e.unstyled,pt:e.ptm("pcBadge")},null,8,["value","class","severity","unstyled","pt"])):j("",!0)]})]}),_:3},16,["class","data-p"])),[[d]])}le.render=Qo;var tn=w.extend({name:"focustrap-directive"}),en=f.extend({style:tn});function et(e){"@babel/helpers - typeof";return et=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},et(e)}function At(e,o){var n=Object.keys(e);if(Object.getOwnPropertySymbols){var r=Object.getOwnPropertySymbols(e);o&&(r=r.filter(function(a){return Object.getOwnPropertyDescriptor(e,a).enumerable})),n.push.apply(n,r)}return n}function Dt(e){for(var o=1;o<arguments.length;o++){var n=arguments[o]!=null?arguments[o]:{};o%2?At(Object(n),!0).forEach(function(r){on(e,r,n[r])}):Object.getOwnPropertyDescriptors?Object.defineProperties(e,Object.getOwnPropertyDescriptors(n)):At(Object(n)).forEach(function(r){Object.defineProperty(e,r,Object.getOwnPropertyDescriptor(n,r))})}return e}function on(e,o,n){return(o=nn(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function nn(e){var o=rn(e,"string");return et(o)=="symbol"?o:o+""}function rn(e,o){if(et(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(et(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var an=en.extend("focustrap",{mounted:function(e,o){var n=o.value||{},r=n.disabled;r||(this.createHiddenFocusableElements(e,o),this.bind(e,o),this.autoElementFocus(e,o)),e.setAttribute("data-pd-focustrap",!0),this.$el=e},updated:function(e,o){var n=o.value||{},r=n.disabled;r&&this.unbind(e)},unmounted:function(e){this.unbind(e)},methods:{getComputedSelector:function(e){return':not(.p-hidden-focusable):not([data-p-hidden-focusable="true"])'.concat(e??"")},bind:function(e,o){var n=this,r=o.value||{},a=r.onFocusIn,i=r.onFocusOut;e.$_pfocustrap_mutationobserver=new MutationObserver(function(l){l.forEach(function(u){if(u.type==="childList"&&!e.contains(document.activeElement)){var d=function(s){var c=Ct(s)?Ct(s,n.getComputedSelector(e.$_pfocustrap_focusableselector))?s:Z(e,n.getComputedSelector(e.$_pfocustrap_focusableselector)):Z(s);return it(c)?c:s.nextSibling&&d(s.nextSibling)};U(d(u.nextSibling))}})}),e.$_pfocustrap_mutationobserver.disconnect(),e.$_pfocustrap_mutationobserver.observe(e,{childList:!0}),e.$_pfocustrap_focusinlistener=function(l){return a&&a(l)},e.$_pfocustrap_focusoutlistener=function(l){return i&&i(l)},e.addEventListener("focusin",e.$_pfocustrap_focusinlistener),e.addEventListener("focusout",e.$_pfocustrap_focusoutlistener)},unbind:function(e){e.$_pfocustrap_mutationobserver&&e.$_pfocustrap_mutationobserver.disconnect(),e.$_pfocustrap_focusinlistener&&e.removeEventListener("focusin",e.$_pfocustrap_focusinlistener)&&(e.$_pfocustrap_focusinlistener=null),e.$_pfocustrap_focusoutlistener&&e.removeEventListener("focusout",e.$_pfocustrap_focusoutlistener)&&(e.$_pfocustrap_focusoutlistener=null)},autoFocus:function(e){this.autoElementFocus(this.$el,{value:Dt(Dt({},e),{},{autoFocus:!0})})},autoElementFocus:function(e,o){var n=o.value||{},r=n.autoFocusSelector,a=r===void 0?"":r,i=n.firstFocusableSelector,l=i===void 0?"":i,u=n.autoFocus,d=u===void 0?!1:u,s=Z(e,"[autofocus]".concat(this.getComputedSelector(a)));d&&!s&&(s=Z(e,this.getComputedSelector(l))),U(s)},onFirstHiddenElementFocus:function(e){var o,n=e.currentTarget,r=e.relatedTarget,a=r===n.$_pfocustrap_lasthiddenfocusableelement||!((o=this.$el)!==null&&o!==void 0&&o.contains(r))?Z(n.parentElement,this.getComputedSelector(n.$_pfocustrap_focusableselector)):n.$_pfocustrap_lasthiddenfocusableelement;U(a)},onLastHiddenElementFocus:function(e){var o,n=e.currentTarget,r=e.relatedTarget,a=r===n.$_pfocustrap_firsthiddenfocusableelement||!((o=this.$el)!==null&&o!==void 0&&o.contains(r))?he(n.parentElement,this.getComputedSelector(n.$_pfocustrap_focusableselector)):n.$_pfocustrap_firsthiddenfocusableelement;U(a)},createHiddenFocusableElements:function(e,o){var n=this,r=o.value||{},a=r.tabIndex,i=a===void 0?0:a,l=r.firstFocusableSelector,u=l===void 0?"":l,d=r.lastFocusableSelector,s=d===void 0?"":d,c=function(g){return Xt("span",{class:"p-hidden-accessible p-hidden-focusable",tabIndex:i,role:"presentation","aria-hidden":!0,"data-p-hidden-accessible":!0,"data-p-hidden-focusable":!0,onFocus:g?.bind(n)})},m=c(this.onFirstHiddenElementFocus),p=c(this.onLastHiddenElementFocus);m.$_pfocustrap_lasthiddenfocusableelement=p,m.$_pfocustrap_focusableselector=u,m.setAttribute("data-pc-section","firstfocusableelement"),p.$_pfocustrap_firsthiddenfocusableelement=m,p.$_pfocustrap_focusableselector=s,p.setAttribute("data-pc-section","lastfocusableelement"),e.prepend(m),e.append(p)}}}),se={name:"Portal",props:{appendTo:{type:[String,Object],default:"body"},disabled:{type:Boolean,default:!1}},data:function(){return{mounted:!1}},mounted:function(){this.mounted=ve()},computed:{inline:function(){return this.disabled||this.appendTo==="self"}}};function ln(e,o,n,r,a,i){return i.inline?_(e.$slots,"default",{key:0}):a.mounted?(S(),B(Ce,{key:1,to:n.appendTo},[_(e.$slots,"default")],8,["to"])):j("",!0)}se.render=ln;function Bt(){ke({variableName:Yt("scrollbar.width").name})}function Mt(){ye({variableName:Yt("scrollbar.width").name})}var sn=`
    .p-dialog {
        max-height: 90%;
        transform: scale(1);
        border-radius: dt('dialog.border.radius');
        box-shadow: dt('dialog.shadow');
        background: dt('dialog.background');
        border: 1px solid dt('dialog.border.color');
        color: dt('dialog.color');
        will-change: transform;
    }

    .p-dialog-content {
        overflow-y: auto;
        padding: dt('dialog.content.padding');
        flex-grow: 1;
    }

    .p-dialog-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-shrink: 0;
        padding: dt('dialog.header.padding');
    }

    .p-dialog-title {
        font-weight: dt('dialog.title.font.weight');
        font-size: dt('dialog.title.font.size');
    }

    .p-dialog-footer {
        flex-shrink: 0;
        padding: dt('dialog.footer.padding');
        display: flex;
        justify-content: flex-end;
        gap: dt('dialog.footer.gap');
    }

    .p-dialog-header-actions {
        display: flex;
        align-items: center;
        gap: dt('dialog.header.gap');
    }

    .p-dialog-top .p-dialog,
    .p-dialog-bottom .p-dialog,
    .p-dialog-left .p-dialog,
    .p-dialog-right .p-dialog,
    .p-dialog-topleft .p-dialog,
    .p-dialog-topright .p-dialog,
    .p-dialog-bottomleft .p-dialog,
    .p-dialog-bottomright .p-dialog {
        margin: 1rem;
    }

    .p-dialog-maximized {
        width: 100vw !important;
        height: 100vh !important;
        top: 0px !important;
        left: 0px !important;
        max-height: 100%;
        height: 100%;
        border-radius: 0;
    }

    .p-dialog .p-resizable-handle {
        position: absolute;
        font-size: 0.1px;
        display: block;
        cursor: se-resize;
        width: 12px;
        height: 12px;
        right: 1px;
        bottom: 1px;
    }

    .p-dialog-enter-active {
        animation: p-animate-dialog-enter 300ms cubic-bezier(.19,1,.22,1);
    }

    .p-dialog-leave-active {
        animation: p-animate-dialog-leave 300ms cubic-bezier(.19,1,.22,1);
    }

    @keyframes p-animate-dialog-enter {
        from {
            opacity: 0;
            transform: scale(0.93);
        }
    }

    @keyframes p-animate-dialog-leave {
        to {
            opacity: 0;
            transform: scale(0.93);
        }
    }
`,un={mask:function(e){var o=e.position,n=e.modal;return{position:"fixed",height:"100%",width:"100%",left:0,top:0,display:"flex",justifyContent:o==="left"||o==="topleft"||o==="bottomleft"?"flex-start":o==="right"||o==="topright"||o==="bottomright"?"flex-end":"center",alignItems:o==="top"||o==="topleft"||o==="topright"?"flex-start":o==="bottom"||o==="bottomleft"||o==="bottomright"?"flex-end":"center",pointerEvents:n?"auto":"none"}},root:{display:"flex",flexDirection:"column",pointerEvents:"auto"}},dn={mask:function(e){var o=e.props,n=["left","right","top","topleft","topright","bottom","bottomleft","bottomright"],r=n.find(function(a){return a===o.position});return["p-dialog-mask",{"p-overlay-mask p-overlay-mask-enter-active":o.modal},r?"p-dialog-".concat(r):""]},root:function(e){var o=e.props,n=e.instance;return["p-dialog p-component",{"p-dialog-maximized":o.maximizable&&n.maximized}]},header:"p-dialog-header",title:"p-dialog-title",headerActions:"p-dialog-header-actions",pcMaximizeButton:"p-dialog-maximize-button",pcCloseButton:"p-dialog-close-button",content:"p-dialog-content",footer:"p-dialog-footer"},cn=w.extend({name:"dialog",style:sn,classes:dn,inlineStyles:un}),bn={name:"BaseDialog",extends:ut,props:{header:{type:null,default:null},footer:{type:null,default:null},visible:{type:Boolean,default:!1},modal:{type:Boolean,default:null},contentStyle:{type:null,default:null},contentClass:{type:String,default:null},contentProps:{type:null,default:null},maximizable:{type:Boolean,default:!1},dismissableMask:{type:Boolean,default:!1},closable:{type:Boolean,default:!0},closeOnEscape:{type:Boolean,default:!0},showHeader:{type:Boolean,default:!0},blockScroll:{type:Boolean,default:!1},baseZIndex:{type:Number,default:0},autoZIndex:{type:Boolean,default:!0},position:{type:String,default:"center"},breakpoints:{type:Object,default:null},draggable:{type:Boolean,default:!0},keepInViewport:{type:Boolean,default:!0},minX:{type:Number,default:0},minY:{type:Number,default:0},appendTo:{type:[String,Object],default:"body"},closeIcon:{type:String,default:void 0},maximizeIcon:{type:String,default:void 0},minimizeIcon:{type:String,default:void 0},closeButtonProps:{type:Object,default:function(){return{severity:"secondary",text:!0,rounded:!0}}},maximizeButtonProps:{type:Object,default:function(){return{severity:"secondary",text:!0,rounded:!0}}},_instance:null},style:cn,provide:function(){return{$pcDialog:this,$parentInstance:this}}},ue={name:"Dialog",extends:bn,inheritAttrs:!1,emits:["update:visible","show","hide","after-hide","maximize","unmaximize","dragstart","dragend"],provide:function(){var e=this;return{dialogRef:_e(function(){return e._instance})}},data:function(){return{containerVisible:this.visible,maximized:!1,focusableMax:null,focusableClose:null,target:null}},documentKeydownListener:null,container:null,mask:null,content:null,headerContainer:null,footerContainer:null,maximizableButton:null,closeButton:null,styleElement:null,dragging:null,documentDragListener:null,documentDragEndListener:null,lastPageX:null,lastPageY:null,maskMouseDownTarget:null,updated:function(){this.visible&&(this.containerVisible=this.visible)},beforeUnmount:function(){this.unbindDocumentState(),this.unbindGlobalListeners(),this.destroyStyle(),this.mask&&this.autoZIndex&&bt.clear(this.mask),this.container=null,this.mask=null},mounted:function(){this.breakpoints&&this.createStyle()},methods:{close:function(){this.$emit("update:visible",!1)},onEnter:function(){this.$emit("show"),this.target=document.activeElement,this.enableDocumentSettings(),this.bindGlobalListeners(),this.autoZIndex&&bt.set("modal",this.mask,this.baseZIndex||this.$primevue.config.zIndex.modal)},onAfterEnter:function(){this.focus()},onBeforeLeave:function(){this.modal&&!this.isUnstyled&&Kt(this.mask,"p-overlay-mask-leave-active"),this.dragging&&this.documentDragEndListener&&this.documentDragEndListener()},onLeave:function(){this.$emit("hide"),U(this.target),this.target=null,this.focusableClose=null,this.focusableMax=null},onAfterLeave:function(){this.autoZIndex&&bt.clear(this.mask),this.containerVisible=!1,this.unbindDocumentState(),this.unbindGlobalListeners(),this.$emit("after-hide")},onMaskMouseDown:function(e){this.maskMouseDownTarget=e.target},onMaskMouseUp:function(){this.dismissableMask&&this.modal&&this.mask===this.maskMouseDownTarget&&this.close()},focus:function(){var e=function(n){return n&&n.querySelector("[autofocus]")},o=this.$slots.footer&&e(this.footerContainer);o||(o=this.$slots.header&&e(this.headerContainer),o||(o=this.$slots.default&&e(this.content),o||(this.maximizable?(this.focusableMax=!0,o=this.maximizableButton):(this.focusableClose=!0,o=this.closeButton)))),o&&U(o,{focusVisible:!0})},maximize:function(e){this.maximized?(this.maximized=!1,this.$emit("unmaximize",e)):(this.maximized=!0,this.$emit("maximize",e)),this.modal||(this.maximized?Bt():Mt())},enableDocumentSettings:function(){(this.modal||!this.modal&&this.blockScroll||this.maximizable&&this.maximized)&&Bt()},unbindDocumentState:function(){(this.modal||!this.modal&&this.blockScroll||this.maximizable&&this.maximized)&&Mt()},onKeyDown:function(e){e.code==="Escape"&&this.closeOnEscape&&!e.isComposing&&this.close()},bindDocumentKeyDownListener:function(){this.documentKeydownListener||(this.documentKeydownListener=this.onKeyDown.bind(this),window.document.addEventListener("keydown",this.documentKeydownListener))},unbindDocumentKeyDownListener:function(){this.documentKeydownListener&&(window.document.removeEventListener("keydown",this.documentKeydownListener),this.documentKeydownListener=null)},containerRef:function(e){this.container=e},maskRef:function(e){this.mask=e},contentRef:function(e){this.content=e},headerContainerRef:function(e){this.headerContainer=e},footerContainerRef:function(e){this.footerContainer=e},maximizableRef:function(e){this.maximizableButton=e?e.$el:void 0},closeButtonRef:function(e){this.closeButton=e?e.$el:void 0},createStyle:function(){if(!this.styleElement&&!this.isUnstyled){var e;this.styleElement=document.createElement("style"),this.styleElement.type="text/css",$e(this.styleElement,"nonce",(e=this.$primevue)===null||e===void 0||(e=e.config)===null||e===void 0||(e=e.csp)===null||e===void 0?void 0:e.nonce),document.head.appendChild(this.styleElement);var o="";for(var n in this.breakpoints)o+=`
                        @media screen and (max-width: `.concat(n,`) {
                            .p-dialog[`).concat(this.$attrSelector,`] {
                                width: `).concat(this.breakpoints[n],` !important;
                            }
                        }
                    `);this.styleElement.innerHTML=o}},destroyStyle:function(){this.styleElement&&(document.head.removeChild(this.styleElement),this.styleElement=null)},initDrag:function(e){e.target.closest("div").getAttribute("data-pc-section")!=="headeractions"&&this.draggable&&(this.dragging=!0,this.lastPageX=e.pageX,this.lastPageY=e.pageY,this.container.style.margin="0",document.body.setAttribute("data-p-unselectable-text","true"),!this.isUnstyled&&Se(document.body,{"user-select":"none"}),this.$emit("dragstart",e))},bindGlobalListeners:function(){this.draggable&&(this.bindDocumentDragListener(),this.bindDocumentDragEndListener()),this.closeOnEscape&&this.bindDocumentKeyDownListener()},unbindGlobalListeners:function(){this.unbindDocumentDragListener(),this.unbindDocumentDragEndListener(),this.unbindDocumentKeyDownListener()},bindDocumentDragListener:function(){var e=this;this.documentDragListener=function(o){if(e.dragging){var n=Rt(e.container),r=Zt(e.container),a=o.pageX-e.lastPageX,i=o.pageY-e.lastPageY,l=e.container.getBoundingClientRect(),u=l.left+a,d=l.top+i,s=xe(),c=getComputedStyle(e.container),m=parseFloat(c.marginLeft),p=parseFloat(c.marginTop);e.container.style.position="fixed",e.keepInViewport?(u>=e.minX&&u+n<s.width&&(e.lastPageX=o.pageX,e.container.style.left=u-m+"px"),d>=e.minY&&d+r<s.height&&(e.lastPageY=o.pageY,e.container.style.top=d-p+"px")):(e.lastPageX=o.pageX,e.container.style.left=u-m+"px",e.lastPageY=o.pageY,e.container.style.top=d-p+"px")}},window.document.addEventListener("mousemove",this.documentDragListener)},unbindDocumentDragListener:function(){this.documentDragListener&&(window.document.removeEventListener("mousemove",this.documentDragListener),this.documentDragListener=null)},bindDocumentDragEndListener:function(){var e=this;this.documentDragEndListener=function(o){e.dragging&&(e.dragging=!1,document.body.removeAttribute("data-p-unselectable-text"),!e.isUnstyled&&(document.body.style["user-select"]=""),e.$emit("dragend",o))},window.document.addEventListener("mouseup",this.documentDragEndListener)},unbindDocumentDragEndListener:function(){this.documentDragEndListener&&(window.document.removeEventListener("mouseup",this.documentDragEndListener),this.documentDragEndListener=null)}},computed:{maximizeIconComponent:function(){return this.maximized?this.minimizeIcon?"span":"WindowMinimizeIcon":this.maximizeIcon?"span":"WindowMaximizeIcon"},ariaLabelledById:function(){return this.header!=null||this.$attrs["aria-labelledby"]!==null?this.$id+"_header":null},closeAriaLabel:function(){return this.$primevue.config.locale.aria?this.$primevue.config.locale.aria.close:void 0},dataP:function(){return R({maximized:this.maximized,modal:this.modal})}},directives:{ripple:ae,focustrap:an},components:{Button:le,Portal:se,WindowMinimizeIcon:ne,WindowMaximizeIcon:oe,TimesIcon:ee}};function ot(e){"@babel/helpers - typeof";return ot=typeof Symbol=="function"&&typeof Symbol.iterator=="symbol"?function(o){return typeof o}:function(o){return o&&typeof Symbol=="function"&&o.constructor===Symbol&&o!==Symbol.prototype?"symbol":typeof o},ot(e)}function Vt(e,o){var n=Object.keys(e);if(Object.getOwnPropertySymbols){var r=Object.getOwnPropertySymbols(e);o&&(r=r.filter(function(a){return Object.getOwnPropertyDescriptor(e,a).enumerable})),n.push.apply(n,r)}return n}function Nt(e){for(var o=1;o<arguments.length;o++){var n=arguments[o]!=null?arguments[o]:{};o%2?Vt(Object(n),!0).forEach(function(r){pn(e,r,n[r])}):Object.getOwnPropertyDescriptors?Object.defineProperties(e,Object.getOwnPropertyDescriptors(n)):Vt(Object(n)).forEach(function(r){Object.defineProperty(e,r,Object.getOwnPropertyDescriptor(n,r))})}return e}function pn(e,o,n){return(o=mn(o))in e?Object.defineProperty(e,o,{value:n,enumerable:!0,configurable:!0,writable:!0}):e[o]=n,e}function mn(e){var o=gn(e,"string");return ot(o)=="symbol"?o:o+""}function gn(e,o){if(ot(e)!="object"||!e)return e;var n=e[Symbol.toPrimitive];if(n!==void 0){var r=n.call(e,o);if(ot(r)!="object")return r;throw new TypeError("@@toPrimitive must return a primitive value.")}return(o==="string"?String:Number)(e)}var fn=["data-p"],hn=["aria-labelledby","aria-modal","data-p"],vn=["id"],yn=["data-p"];function kn(e,o,n,r,a,i){var l=D("Button"),u=D("Portal"),d=Wt("focustrap");return S(),B(u,{appendTo:e.appendTo},{default:N(function(){return[a.containerVisible?(S(),O("div",k({key:0,ref:i.maskRef,class:e.cx("mask"),style:e.sx("mask",!0,{position:e.position,modal:e.modal}),onMousedown:o[1]||(o[1]=function(){return i.onMaskMouseDown&&i.onMaskMouseDown.apply(i,arguments)}),onMouseup:o[2]||(o[2]=function(){return i.onMaskMouseUp&&i.onMaskMouseUp.apply(i,arguments)}),"data-p":i.dataP},e.ptm("mask")),[F(Pe,k({name:"p-dialog",onEnter:i.onEnter,onAfterEnter:i.onAfterEnter,onBeforeLeave:i.onBeforeLeave,onLeave:i.onLeave,onAfterLeave:i.onAfterLeave,appear:""},e.ptm("transition")),{default:N(function(){return[e.visible?qt((S(),O("div",k({key:0,ref:i.containerRef,class:e.cx("root"),style:e.sx("root"),role:"dialog","aria-labelledby":i.ariaLabelledById,"aria-modal":e.modal,"data-p":i.dataP},e.ptmi("root")),[e.$slots.container?_(e.$slots,"container",{key:0,closeCallback:i.close,maximizeCallback:function(s){return i.maximize(s)},initDragCallback:i.initDrag}):(S(),O(Oe,{key:1},[e.showHeader?(S(),O("div",k({key:0,ref:i.headerContainerRef,class:e.cx("header"),onMousedown:o[0]||(o[0]=function(){return i.initDrag&&i.initDrag.apply(i,arguments)})},e.ptm("header")),[_(e.$slots,"header",{class:lt(e.cx("title"))},function(){return[e.header?(S(),O("span",k({key:0,id:i.ariaLabelledById,class:e.cx("title")},e.ptm("title")),at(e.header),17,vn)):j("",!0)]}),M("div",k({class:e.cx("headerActions")},e.ptm("headerActions")),[e.maximizable?_(e.$slots,"maximizebutton",{key:0,maximized:a.maximized,maximizeCallback:function(s){return i.maximize(s)}},function(){return[F(l,k({ref:i.maximizableRef,autofocus:a.focusableMax,class:e.cx("pcMaximizeButton"),onClick:i.maximize,tabindex:e.maximizable?"0":"-1",unstyled:e.unstyled},e.maximizeButtonProps,{pt:e.ptm("pcMaximizeButton"),"data-pc-group-section":"headericon"}),{icon:N(function(s){return[_(e.$slots,"maximizeicon",{maximized:a.maximized},function(){return[(S(),B(mt(i.maximizeIconComponent),k({class:[s.class,a.maximized?e.minimizeIcon:e.maximizeIcon]},e.ptm("pcMaximizeButton").icon),null,16,["class"]))]})]}),_:3},16,["autofocus","class","onClick","tabindex","unstyled","pt"])]}):j("",!0),e.closable?_(e.$slots,"closebutton",{key:1,closeCallback:i.close},function(){return[F(l,k({ref:i.closeButtonRef,autofocus:a.focusableClose,class:e.cx("pcCloseButton"),onClick:i.close,"aria-label":i.closeAriaLabel,unstyled:e.unstyled},e.closeButtonProps,{pt:e.ptm("pcCloseButton"),"data-pc-group-section":"headericon"}),{icon:N(function(s){return[_(e.$slots,"closeicon",{},function(){return[(S(),B(mt(e.closeIcon?"span":"TimesIcon"),k({class:[e.closeIcon,s.class]},e.ptm("pcCloseButton").icon),null,16,["class"]))]})]}),_:3},16,["autofocus","class","onClick","aria-label","unstyled","pt"])]}):j("",!0)],16)],16)):j("",!0),M("div",k({ref:i.contentRef,class:[e.cx("content"),e.contentClass],style:e.contentStyle,"data-p":i.dataP},Nt(Nt({},e.contentProps),e.ptm("content"))),[_(e.$slots,"default")],16,yn),e.footer||e.$slots.footer?(S(),O("div",k({key:1,ref:i.footerContainerRef,class:e.cx("footer")},e.ptm("footer")),[_(e.$slots,"footer",{},function(){return[Gt(at(e.footer),1)]})],16)):j("",!0)],64))],16,hn)),[[d,{disabled:!e.modal}]]):j("",!0)]}),_:3},16,["onEnter","onAfterEnter","onBeforeLeave","onLeave","onAfterLeave"])],16,fn)):j("",!0)]}),_:3},8,["appendTo"])}ue.render=kn;const xn={name:"AssistantTextProcessingModal",components:{AssistantTextProcessingForm:je,PrimeDialog:ue,NcButton:Te,CloseIcon:ce},props:{isInsideViewer:{type:Boolean,default:!1},initSelectedTaskId:{type:[Number,null],default:null},initInputs:{type:Object,default:()=>{}},initOutputs:{type:[Object,null],default:null},initSelectedTaskTypeId:{type:[String,null],default:null},actionButtons:{type:Array,default:()=>[]},taskTypeIdList:{type:[Array,null],default:null}},emits:["cancel","cancel-task","background-notify","sync-submit","action-button-clicked","try-again","load-task","new-task"],setup(){return{isSmallMobile:Le()}},data(){return{show:!0,isUnmounted:!1,eventTarget:null,closeButtonTitle:t("assistant","Close"),closeButtonLabel:t("assistant","Close Nextcloud Assistant"),progress:null,taskStatus:null,scheduledAt:null,loading:!1,expectedRuntime:null,startedAt:null,completionExpectedAt:null,isNotifyEnabled:!1,showSyncTaskRunning:!1,taskPosition:null,showScheduleConfirmation:!1,selectedTaskId:this.initSelectedTaskId,inputs:this.initInputs,outputs:this.initOutputs,selectedTaskTypeId:this.initSelectedTaskTypeId}},computed:{shortInput(){const e=this.inputs.input??this.inputs.sourceMaterial??"";return typeof e=="string"?e.length<=200?e:e.slice(0,200)+"…":""}},mounted(){if(console.debug("[assistant] modal's outputs",this.outputs),this.eventTarget=this.$el?.parentElement??null,this.isInsideViewer){const e=this.$refs.modal_content;Ee("viewer:trapElements:changed",e)}},beforeUnmount(){this.isUnmounted=!0},methods:{dispatchModalEvent(e,o){const n=this.eventTarget??this.$refs.modal_content;n&&n.dispatchEvent(new CustomEvent(e,{detail:o,bubbles:!0}))},onCancel(){this.show=!1,this.$emit("cancel"),this.dispatchModalEvent("cancel")},onCancelTask(){this.$emit("cancel-task"),this.dispatchModalEvent("cancel-task")},onBackgroundNotify(e){this.$emit("background-notify",e),this.dispatchModalEvent("background-notify",e)},onSyncSubmit(e){this.$emit("sync-submit",e),this.dispatchModalEvent("sync-submit",e)},onActionButtonClicked(e){this.$emit("action-button-clicked",e),this.dispatchModalEvent("action-button-clicked",e)},onNewTask(){this.$emit("new-task"),this.dispatchModalEvent("new-task")},onTryAgain(e){this.$emit("try-again",e),this.dispatchModalEvent("try-again",e)},onLoadTask(e){this.$emit("load-task",e),this.dispatchModalEvent("load-task",e)}}},Sn={ref:"modal_content",class:"assistant-modal--wrapper"},$n={class:"assistant-modal--content"};function wn(e,o,n,r,a,i){const l=D("CloseIcon"),u=D("NcButton"),d=D("AssistantTextProcessingForm"),s=D("PrimeDialog");return S(),B(s,{visible:a.show,"onUpdate:visible":o[0]||(o[0]=c=>a.show=c),maximizable:"",closable:!1,"dismissable-mask":!1,"close-on-escape":!1,draggable:!r.isSmallMobile,"append-to":"self","base-z-index":n.isInsideViewer?9998:5e3,class:lt(["assistant-modal",{"assistant-modal--fullscreen":r.isSmallMobile}])},{default:N(()=>[M("div",Sn,[M("div",$n,[F(u,{"aria-label":a.closeButtonLabel,title:a.closeButtonTitle,variant:"tertiary",class:"close-button",onClick:i.onCancel},{icon:N(()=>[F(l)]),_:1},8,["aria-label","title","onClick"]),F(d,{class:"form","selected-task-id":a.selectedTaskId,inputs:a.inputs,outputs:a.outputs,"selected-task-type-id":a.selectedTaskTypeId,loading:a.loading,"action-buttons":n.actionButtons,"show-sync-task-running":a.showSyncTaskRunning,"task-position":a.taskPosition,"short-input":i.shortInput,progress:a.progress,"expected-runtime":a.expectedRuntime,"started-at":a.startedAt,"completion-expected-at":a.completionExpectedAt,"is-notify-enabled":a.isNotifyEnabled,"task-type-id-list":n.taskTypeIdList,"task-status":a.taskStatus,"scheduled-at":a.scheduledAt,onSyncSubmit:i.onSyncSubmit,onActionButtonClicked:i.onActionButtonClicked,onTryAgain:i.onTryAgain,onLoadTask:i.onLoadTask,onNewTask:i.onNewTask,onBackgroundNotify:i.onBackgroundNotify,onCancelTask:i.onCancelTask},null,8,["selected-task-id","inputs","outputs","selected-task-type-id","loading","action-buttons","show-sync-task-running","task-position","short-input","progress","expected-runtime","started-at","completion-expected-at","is-notify-enabled","task-type-id-list","task-status","scheduled-at","onSyncSubmit","onActionButtonClicked","onTryAgain","onLoadTask","onNewTask","onBackgroundNotify","onCancelTask"])])],512)]),_:1},8,["visible","draggable","base-z-index","class"])}const rr=Ie(xn,[["render",wn],["__scopeId","data-v-bab5689f"]]);export{rr as default};
//# sourceMappingURL=AssistantTextProcessingModal-CGEu9uuy.chunk.mjs.map
