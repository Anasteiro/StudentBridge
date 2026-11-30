(()=>{var $i=(e=>typeof require<"u"?require:typeof Proxy<"u"?new Proxy(e,{get:(t,r)=>(typeof require<"u"?require:t)[r]}):e)(function(e){if(typeof require<"u")return require.apply(this,arguments);throw Error('Dynamic require of "'+e+'" is not supported')});var hn=typeof self<"u"?self:{};function qe(e,t){e=e.split(".");for(var r,i=hn;e.length&&(r=e.shift());)e.length||t===void 0?i=i[r]&&i[r]!==Object.prototype[r]?i[r]:i[r]={}:i[r]=t}function xi(){throw Error("Invalid UTF8")}function Dp(e,t){return t=String.fromCharCode.apply(null,t),e==null?t:e+t}var Zo,u$,uu,us,Ka=void 0,l$=typeof TextDecoder<"u",d$=typeof TextEncoder<"u";function tm(e){if(d$)e=(u$||=new TextEncoder).encode(e);else{let r=0,i=new Uint8Array(3*e.length);for(let n=0;n<e.length;n++){var t=e.charCodeAt(n);if(t<128)i[r++]=t;else{if(t<2048)i[r++]=t>>6|192;else{if(t>=55296&&t<=57343){if(t<=56319&&n<e.length){let a=e.charCodeAt(++n);if(a>=56320&&a<=57343){t=1024*(t-55296)+a-56320+65536,i[r++]=t>>18|240,i[r++]=t>>12&63|128,i[r++]=t>>6&63|128,i[r++]=63&t|128;continue}n--}t=65533}i[r++]=t>>12|224,i[r++]=t>>6&63|128}i[r++]=63&t|128}}e=r===i.length?i:i.subarray(0,r)}return e}e:{for(Qo=["CLOSURE_FLAGS"],Xa=hn,Ya=0;Ya<Qo.length;Ya++)if((Xa=Xa[Qo[Ya]])==null){us=null;break e}us=Xa}var Qo,Xa,Ya,Lp=us&&us[748402147];function Pp(){var e=hn.navigator;return e&&(e=e.userAgent)?e:""}function Ss(e){return Ss[" "](e),e}uu=Lp==null||Lp,Ss[" "]=function(){};var rm={},Yn=null;function c$(e){var t=e.length,r=3*t/4;r%3?r=Math.floor(r):"=.".indexOf(e[t-1])!=-1&&(r="=.".indexOf(e[t-2])!=-1?r-2:r-1);var i=new Uint8Array(r),n=0;return(function(a,s){function o(d){for(;u<a.length;){let h=a.charAt(u++),p=Yn[h];if(p!=null)return p;if(!/^[\s\xa0]*$/.test(h))throw Error("Unknown base64 encoding at char: "+h)}return d}im();for(var u=0;;){let d=o(-1),h=o(0),p=o(64),f=o(64);if(f===64&&d===-1)break;s(d<<2|h>>4),p!=64&&(s(h<<4&240|p>>2),f!=64&&s(p<<6&192|f))}})(e,function(a){i[n++]=a}),n!==r?i.subarray(0,n):i}function im(){if(!Yn){Yn={};var e="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789".split(""),t=["+/=","+/","-_=","-_.","-_"];for(let r=0;r<5;r++){let i=e.concat(t[r].split(""));rm[r]=i;for(let n=0;n<i.length;n++){let a=i[n];Yn[a]===void 0&&(Yn[a]=n)}}}}var h$=typeof Uint8Array<"u",nm=!(Pp().indexOf("Trident")!=-1||Pp().indexOf("MSIE")!=-1)&&typeof btoa=="function",Up=/[-_.]/g,p$={"-":"+",_:"/",".":"="};function f$(e){return p$[e]||""}function am(e){if(!nm)return c$(e);e=Up.test(e)?e.replace(Up,f$):e,e=atob(e);var t=new Uint8Array(e.length);for(let r=0;r<e.length;r++)t[r]=e.charCodeAt(r);return t}function Du(e){return h$&&e!=null&&e instanceof Uint8Array}var pn={};function Ri(){return m$||=new xr(null,pn)}function Lu(e){sm(pn);var t=e.h;return(t=t==null||Du(t)?t:typeof t=="string"?am(t):null)==null?t:e.h=t}var m$,xr=class{i(){return new Uint8Array(Lu(this)||0)}constructor(e,t){if(sm(t),this.h=e,e!=null&&e.length===0)throw Error("ByteString should be constructed with non-empty values")}};function sm(e){if(e!==pn)throw Error("illegal external caller")}function om(e,t){e.__closure__error__context__984382||(e.__closure__error__context__984382={}),e.__closure__error__context__984382.severity=t}var g$=void 0;function ea(e){return om(e=Error(e),"warning"),e}function fn(e,t){if(e!=null){var r=g$??={},i=r[e]||0;i>=t||(r[e]=i+1,om(e=Error(),"incident"),(function(n){hn.setTimeout(()=>{throw n},0)})(e))}}function Bi(){return typeof BigInt=="function"}var En=typeof Symbol=="function"&&typeof Symbol()=="symbol";function qr(e,t,r=!1){return typeof Symbol=="function"&&typeof Symbol()=="symbol"?r&&Symbol.for&&e?Symbol.for(e):e!=null?Symbol(e):Symbol():t}var di,y$=qr("jas",void 0,!0),Fp=qr(void 0,"0di"),jn=qr(void 0,"1oa"),Er=qr(void 0,Symbol()),_$=qr(void 0,"0ub"),w$=qr(void 0,"0ubs"),lu=qr(void 0,"0ubsb"),v$=qr(void 0,"0actk"),um=qr("m_m","jb",!0),lm={Va:{value:0,configurable:!0,writable:!0,enumerable:!1}},dm=Object.defineProperties,re=En?y$:"Va",Gp=[];function sa(e,t){En||re in e||dm(e,lm),e[re]|=t}function ut(e,t){En||re in e||dm(e,lm),e[re]=t}function kn(e){return sa(e,34),e}function ta(e){return sa(e,8192),e}function Pu(e,t){return 2&t&&(e|=2),1|e}ut(Gp,7),di=Object.freeze(Gp);var cm={};function mn(e){return e!=null&&e[um]===cm}function xt(e,t){return t===void 0?e.i!==zi&&!!(2&e.B[re]):!!(2&t)&&e.i!==zi}var zi={};function Is(e,t){if(e!=null){if(typeof e=="string")e=e?new xr(e,pn):Ri();else if(!(e instanceof xr))if(Du(e))e=e.length?new xr(new Uint8Array(e),pn):Ri();else{if(!t)throw Error();e=void 0}}return e}var ls=class{constructor(t,r,i){this.h=t,this.i=r,this.l=i}next(){var t=this.h.next();return t.done||(t.value=this.i.call(this.l,t.value)),t}[Symbol.iterator](){return this}};function hm(e,t,r){var i,n=128&t?0:-1,a=e.length;(i=!!a)&&(i=(i=e[a-1])!=null&&typeof i=="object"&&i.constructor===Object);var s=a+(i?-1:0);for(t=128&t?1:0;t<s;t++)r(t-n,e[t]);if(i){e=e[a-1];for(let o in e)!isNaN(o)&&r(+o,e[o])}}Object.freeze({});var pm={};function Tn(e){return 128&e?pm:void 0}function As(e){return e.hb=!0,e}var b$=As(e=>typeof e=="number"),Vp=As(e=>typeof e=="string"),$$=As(e=>typeof e=="boolean"),Cs=typeof hn.BigInt=="function"&&typeof hn.BigInt(0)=="bigint";function dt(e){var t=e;if(Vp(t)){if(!/^\s*(?:-?[1-9]\d*|0)?\s*$/.test(t))throw Error(String(t))}else if(b$(t)&&!Number.isSafeInteger(t))throw Error(String(t));return Cs?BigInt(e):e=$$(e)?e?"1":"0":Vp(e)?e.trim()||"0":String(e)}var du=As(e=>Cs?e>=E$&&e<=T$:e[0]==="-"?Wp(e,x$):Wp(e,k$)),x$=Number.MIN_SAFE_INTEGER.toString(),E$=Cs?BigInt(Number.MIN_SAFE_INTEGER):void 0,k$=Number.MAX_SAFE_INTEGER.toString(),T$=Cs?BigInt(Number.MAX_SAFE_INTEGER):void 0;function Wp(e,t){if(e.length>t.length)return!1;if(e.length<t.length||e===t)return!0;for(let r=0;r<e.length;r++){let i=e[r],n=t[r];if(i>n)return!1;if(i<n)return!0}}var fm,S$=typeof Uint8Array.prototype.slice=="function",Oe=0,De=0;function cu(e){var t=e>>>0;Oe=t,De=(e-t)/4294967296>>>0}function Ni(e){if(e<0){cu(-e);let[t,r]=Gu(Oe,De);Oe=t>>>0,De=r>>>0}else cu(e)}function Uu(e){var t=fm||=new DataView(new ArrayBuffer(8));t.setFloat32(0,+e,!0),De=0,Oe=t.getUint32(0,!0)}function mm(e,t){var r=4294967296*t+(e>>>0);return Number.isSafeInteger(r)?r:gn(e,t)}function I$(e,t){return dt(Bi()?BigInt.asUintN(64,(BigInt(t>>>0)<<BigInt(32))+BigInt(e>>>0)):gn(e,t))}function gm(e,t){return Bi()?dt(BigInt.asIntN(64,(BigInt.asUintN(32,BigInt(t))<<BigInt(32))+BigInt.asUintN(32,BigInt(e)))):dt(Fu(e,t))}function gn(e,t){if(e>>>=0,(t>>>=0)<=2097151)var r=""+(4294967296*t+e);else Bi()?r=""+(BigInt(t)<<BigInt(32)|BigInt(e)):(e=(16777215&e)+6777216*(r=16777215&(e>>>24|t<<8))+6710656*(t=t>>16&65535),r+=8147497*t,t*=2,e>=1e7&&(r+=e/1e7>>>0,e%=1e7),r>=1e7&&(t+=r/1e7>>>0,r%=1e7),r=t+qp(r)+qp(e));return r}function qp(e){return e=String(e),"0000000".slice(e.length)+e}function Fu(e,t){if(2147483648&t)if(Bi())e=""+(BigInt(0|t)<<BigInt(32)|BigInt(e>>>0));else{let[r,i]=Gu(e,t);e="-"+gn(r,i)}else e=gn(e,t);return e}function oa(e){if(e.length<16)Ni(Number(e));else if(Bi())e=BigInt(e),Oe=Number(e&BigInt(4294967295))>>>0,De=Number(e>>BigInt(32)&BigInt(4294967295));else{let t=+(e[0]==="-");De=Oe=0;let r=e.length;for(let i=t,n=(r-t)%6+t;n<=r;i=n,n+=6){let a=Number(e.slice(i,n));De*=1e6,(Oe=1e6*Oe+a)>=4294967296&&(De+=Math.trunc(Oe/4294967296),De>>>=0,Oe>>>=0)}if(t){let[i,n]=Gu(Oe,De);Oe=i,De=n}}}function Gu(e,t){return t=~t,e?e=1+~e:t+=1,[e,t]}function nr(e){return Array.prototype.slice.call(e)}var Ii=typeof BigInt=="function"?BigInt.asIntN:void 0,hu=typeof BigInt=="function"?BigInt.asUintN:void 0,ar=Number.isSafeInteger,ua=Number.isFinite,ui=Math.trunc,A$=dt(0);function ym(e){if(typeof e!="number")throw Error(`Value of float/double field must be a number, found ${typeof e}: ${e}`);return e}function Bt(e){return e==null||typeof e=="number"?e:e==="NaN"||e==="Infinity"||e==="-Infinity"?Number(e):void 0}function ds(e){if(typeof e!="boolean"){var t=typeof e;throw Error(`Expected boolean but got ${t!="object"?t:e?Array.isArray(e)?"array":t:"null"}: ${e}`)}return e}var C$=/^-?([1-9][0-9]*|0)(\.[0-9]+)?$/;function Sn(e){switch(typeof e){case"bigint":return!0;case"number":return ua(e);case"string":return C$.test(e);default:return!1}}function Fr(e){if(e!=null){if(!ua(e))throw ea("enum");e|=0}return e}function Mi(e){if(e==null)return e;if(typeof e=="string"&&e)e=+e;else if(typeof e!="number")return;return ua(e)?0|e:void 0}function _m(e){if(e==null)return e;if(typeof e=="string"&&e)e=+e;else if(typeof e!="number")return;return ua(e)?e>>>0:void 0}function wm(e,t){if(t??=1024,!Sn(e))throw ea("int64");var r=typeof e;switch(t){case 512:switch(r){case"string":return cs(e);case"bigint":return String(Ii(64,e));default:return pu(e)}case 1024:switch(r){case"string":return $m(e);case"bigint":return dt(Ii(64,e));default:return dt(ar(e)?e:pu(e))}case 0:switch(r){case"string":return cs(e);case"bigint":return dt(Ii(64,e));default:return Vu(e)}default:return(function(i,n=`unexpected value ${i}!`){throw Error(n)})(t,"Unknown format requested type for int64")}}function vm(e){var t=e.length;return(e[0]==="-"?t<20||t===20&&e<="-9223372036854775808":t<19||t===19&&e<="9223372036854775807")?e:(oa(e),Fu(Oe,De))}function bm(e){if(e[0]==="-")var t=!1;else t=(t=e.length)<20||t===20&&e<="18446744073709551615";return t?e:(oa(e),gn(Oe,De))}function Vu(e){if(e=ui(e),!ar(e)){Ni(e);var t=Oe,r=De;(e=2147483648&r)&&(r=~r>>>0,(t=1+~t>>>0)==0&&(r=r+1>>>0)),e=typeof(t=mm(t,r))=="number"?e?-t:t:e?"-"+t:t}return e}function pu(e){return e=ui(e),ar(e)?e=String(e):(Ni(e),e=Fu(Oe,De)),e}function cs(e){var t=ui(Number(e));return ar(t)?String(t):((t=e.indexOf("."))!==-1&&(e=e.substring(0,t)),vm(e))}function $m(e){var t=ui(Number(e));return ar(t)?dt(t):((t=e.indexOf("."))!==-1&&(e=e.substring(0,t)),Bi()?dt(Ii(64,BigInt(e))):dt(vm(e)))}function hs(e){var t=typeof e;return e==null?e:t==="bigint"?dt(Ii(64,e)):Sn(e)?t==="string"?$m(e):dt(ar(e)?e:pu(e)):void 0}function Wu(e){if(e==null)return e;var t=typeof e;if(t==="bigint")return String(Ii(64,e));if(Sn(e)){if(t==="string")return cs(e);if(t==="number")return Vu(e)}}function O$(e){if(e==null)return e;var t=typeof e;if(t==="bigint")return String(hu(64,e));if(Sn(e)){if(t==="string")return t=ui(Number(e)),ar(t)&&t>=0?e=String(t):((t=e.indexOf("."))!==-1&&(e=e.substring(0,t)),e=bm(e)),e;if(t==="number")return(function(r){return(r=ui(r))>=0&&ar(r)||(Ni(r),r=mm(Oe,De)),r})(e)}}function xm(e){if(e==null||typeof e=="string"||e instanceof xr)return e}function Em(e){if(typeof e!="string")throw Error();return e}function Pr(e){if(e!=null&&typeof e!="string")throw Error();return e}function vt(e){return e==null||typeof e=="string"?e:void 0}function qu(e,t,r,i){return mn(e)?e:Array.isArray(e)?((i=(r=0|e[re])|32&i|2&i)!==r&&ut(e,i),new t(e)):(r?2&i?((e=t[Fp])||(kn((e=new t).B),e=t[Fp]=e),t=e):t=new t:t=void 0,t)}function R$(e,t,r){return t?wm(e,1024):hs(e)??(r?A$:void 0)}function z$(e){return e}var B$={},N$=(function(){try{return Ss(new class extends Map{constructor(){super()}}),!1}catch{return!0}})(),Qn=class{constructor(){this.h=new Map}get(t){return this.h.get(t)}set(t,r){return this.h.set(t,r),this.size=this.h.size,this}delete(t){return t=this.h.delete(t),this.size=this.h.size,t}clear(){this.h.clear(),this.size=this.h.size}has(t){return this.h.has(t)}entries(){return this.h.entries()}keys(){return this.h.keys()}values(){return this.h.values()}forEach(t,r){return this.h.forEach(t,r)}[Symbol.iterator](){return this.entries()}},M$=N$?(Object.setPrototypeOf(Qn.prototype,Map.prototype),Object.defineProperties(Qn.prototype,{size:{value:0,configurable:!0,enumerable:!0,writable:!0}}),Qn):class extends Map{constructor(){super()}};function jp(e){return e}function Jo(e){if(2&e.N)throw Error("Cannot mutate an immutable Map")}var D$,Vr=class extends M${constructor(e,t,r=jp,i=jp){super(),this.N=0|e[re],this.O=t,this.ca=r,this.na=this.O?L$:i;for(let n=0;n<e.length;n++){let a=e[n],s=r(a[0],!1,!0),o=a[1];t?o===void 0&&(o=null):o=i(a[1],!1,!0,void 0,void 0,this.N),super.set(s,o)}}fa(e){return ta(Array.from(super.entries(),e))}clear(){Jo(this),super.clear()}delete(e){return Jo(this),super.delete(this.ca(e,!0,!1))}entries(){if(this.O){var e=super.keys();e=new ls(e,P$,this)}else e=super.entries();return e}values(){if(this.O){var e=super.keys();e=new ls(e,Vr.prototype.get,this)}else e=super.values();return e}forEach(e,t){this.O?super.forEach((r,i,n)=>{e.call(t,n.get(i),i,n)}):super.forEach(e,t)}set(e,t){return Jo(this),(e=this.ca(e,!0,!1))==null?this:t==null?(super.delete(e),this):super.set(e,this.na(t,!0,!0,this.O,!1,this.N))}fb(e){var t=this.ca(e[0],!1,!0);e=e[1],e=this.O?e===void 0?null:e:this.na(e,!1,!0,void 0,!1,this.N),super.set(t,e)}has(e){return super.has(this.ca(e,!1,!1))}get(e){e=this.ca(e,!1,!1);var t=super.get(e);if(t!==void 0){var r=this.O;return r?((r=this.na(t,!1,!0,r,this.Fa,this.N))!==t&&super.set(e,r),r):t}}[Symbol.iterator](){return this.entries()}};function L$(e,t,r,i,n,a){return e=qu(e,i,r,a),n&&(e=Hu(e)),e}function P$(e){return[e,this.get(e)]}function Hp(){return D$||=new Vr(kn([]),void 0,void 0,void 0,B$)}function Os(e){return Er?e[Er]:void 0}function ps(e,t){for(let r in e)!isNaN(r)&&t(e,+r,e[r])}Vr.prototype.toJSON=void 0;var U$,F$,G$,fu=class{};function V$(e,t){t<100||fn(w$,1)}function Rs(e,t,r,i){var n=i!==void 0;i=!!i;var a,s=Er;!n&&En&&s&&(a=e[s])&&ps(a,V$),s=[];var o=e.length;a=4294967295;var u=!1,d=!!(64&t),h=d?128&t?0:-1:void 0;if(!(1&t)){var p=o&&e[o-1];p!=null&&typeof p=="object"&&p.constructor===Object?a=--o:p=void 0,!d||128&t||n||(u=!0,a=(U$??z$)(a-h,h,e,p,void 0)+h)}t=void 0;for(var f=0;f<o;f++){let g=e[f];if(g!=null&&(g=r(g,i))!=null)if(d&&f>=a){let y=f-h;(t??={})[y]=g}else s[f]=g}if(p)for(let g in p){if((o=p[g])==null||(o=r(o,i))==null)continue;let y;f=+g,d&&!Number.isNaN(f)&&(y=f+h)<a?s[y]=o:(t??={})[g]=o}return t&&(u?s.push(t):s[a]=t),n&&(r=Er)&&(e=Os(e))&&e instanceof fu&&(s[r]=(function(g){var y=new fu;return ps(g,(b,E,v)=>{y[E]=nr(v)}),y.h=g.h,y})(e)),s}function W$(e){return e[0]=ra(e[0]),e[1]=ra(e[1]),e}function ra(e){switch(typeof e){case"number":return Number.isFinite(e)?e:""+e;case"bigint":return du(e)?Number(e):""+e;case"boolean":return e?1:0;case"object":if(Array.isArray(e)){var t=0|e[re];return e.length===0&&1&t?void 0:Rs(e,t,ra)}if(mn(e))return km(e);if(e instanceof xr){if((t=e.h)==null)e="";else if(typeof t=="string")e=t;else{if(nm){for(var r="",i=0,n=t.length-10240;i<n;)r+=String.fromCharCode.apply(null,t.subarray(i,i+=10240));r+=String.fromCharCode.apply(null,i?t.subarray(i):t),t=btoa(r)}else{r===void 0&&(r=0),im(),r=rm[r],i=Array(Math.floor(t.length/3)),n=r[64]||"";let d=0,h=0;for(;d<t.length-2;d+=3){var a=t[d],s=t[d+1],o=t[d+2],u=r[a>>2];a=r[(3&a)<<4|s>>4],s=r[(15&s)<<2|o>>6],o=r[63&o],i[h++]=u+a+s+o}switch(u=0,o=n,t.length-d){case 2:o=r[(15&(u=t[d+1]))<<2]||n;case 1:t=t[d],i[h]=r[t>>2]+r[(3&t)<<4|u>>4]+o+n}t=i.join("")}e=e.h=t}return e}return e instanceof Vr?e=e.size!==0?e.fa(W$):void 0:void 0}return e}function km(e){return Rs(e=e.B,0|e[re],ra)}function Ai(e,t){return Tm(e,t[0],t[1])}function Tm(e,t,r,i=0){if(e==null){var n=32;r?(e=[r],n|=128):e=[],t&&(n=-16760833&n|(1023&t)<<14)}else{if(!Array.isArray(e))throw Error("narr");if(n=0|e[re],uu&&1&n)throw Error("rfarr");if(2048&n&&!(2&n)&&(function(){if(uu)throw Error("carr");fn(v$,5)})(),256&n)throw Error("farr");if(64&n)return(n|i)!==n&&ut(e,n|i),e;if(r&&(n|=128,r!==e[0]))throw Error("mid");e:{n|=64;var a=(r=e).length;if(a){var s=a-1;let u=r[s];if(u!=null&&typeof u=="object"&&u.constructor===Object){if((s-=t=128&n?0:-1)>=1024)throw Error("pvtlmt");for(var o in u)(a=+o)<s&&(r[a+t]=u[o],delete u[o]);n=-16760833&n|(1023&s)<<14;break e}}if(t){if((o=Math.max(t,a-(128&n?0:-1)))>1024)throw Error("spvt");n=-16760833&n|(1023&o)<<14}}}return ut(e,64|n|i),e}function q$(e,t){if(typeof e!="object")return e;if(Array.isArray(e)){var r=0|e[re];return e.length===0&&1&r?void 0:Kp(e,r,t)}if(mn(e))return Xp(e);if(e instanceof Vr){if(2&(t=e.N))return e;if(!e.size)return;if(r=kn(e.fa()),e.O)for(e=0;e<r.length;e++){let i=r[e],n=i[1];n=n==null||typeof n!="object"?void 0:mn(n)?Xp(n):Array.isArray(n)?Kp(n,0|n[re],!!(32&t)):void 0,i[1]=n}return r}return e instanceof xr?e:void 0}function Kp(e,t,r){return 2&t||(!r||4096&t||16&t?e=In(e,t,!1,r&&!(16&t)):(sa(e,34),4&t&&Object.freeze(e))),e}function ju(e,t,r){return e=new e.constructor(t),r&&(e.i=zi),e.o=zi,e}function Xp(e){var t=e.B,r=0|t[re];return xt(e,r)?e:Ku(e,t,r)?ju(e,t):In(t,r)}function In(e,t,r,i){return i??=!!(34&t),e=Rs(e,t,q$,i),i=32,r&&(i|=2),ut(e,t=16769217&t|i),e}function Hu(e){var t=e.B,r=0|t[re];return xt(e,r)?Ku(e,t,r)?ju(e,t,!0):new e.constructor(In(t,r,!1)):e}function An(e){if(e.i!==zi)return!1;var t=e.B;return sa(t=In(t,0|t[re]),2048),e.B=t,e.i=void 0,e.o=void 0,!0}function Di(e){if(!An(e)&&xt(e,0|e.B[re]))throw Error()}function ci(e,t){t===void 0&&(t=0|e[re]),32&t&&!(4096&t)&&ut(e,4096|t)}function Ku(e,t,r){return!!(2&r)||!(!(32&r)||4096&r)&&(ut(t,2|r),e.i=zi,!0)}var Sm=dt(0),ai={};function je(e,t,r,i){if((t=kr(e.B,t,void 0,i))!==null||r&&e.o!==zi)return t}function kr(e,t,r,i){if(t===-1)return null;var n=t+(r?0:-1),a=e.length-1;if(!(a<1+(r?0:-1))){if(n>=a){var s=e[a];if(s!=null&&typeof s=="object"&&s.constructor===Object){r=s[t];var o=!0}else{if(n!==a)return;r=s}}else r=e[n];if(i&&r!=null){if((i=i(r))==null)return i;if(!Object.is(i,r))return o?s[t]=i:e[n]=i,i}return r}}function ge(e,t,r,i){Di(e);var n=e.B;return ot(n,0|n[re],t,r,i),e}function ot(e,t,r,i,n){var a=r+(n?0:-1),s=e.length-1;if(s>=1+(n?0:-1)&&a>=s){let o=e[s];if(o!=null&&typeof o=="object"&&o.constructor===Object)return o[r]=i,t}return a<=s?(e[a]=i,t):(i!==void 0&&(r>=(s=(t??=0|e[re])>>14&1023||536870912)?i!=null&&(e[s+(n?0:-1)]={[r]:i}):e[a]=i),t)}function Im(e,t){return mn(e=kr(e.B,t))||Array.isArray(e)}function Am(e,t,r){return Im(e,t=zm(e,r)===t?t:-1)}function Ti(e,t,r,i,n){var a=e.B,s=0|a[re];i=i&&i!==4?i!==1&&(e?xt(e,s):2&s)?1:i:4,n=!!n||i===3,i===2&&An(e)&&(s=0|(a=e.B)[re]);var o=(e=Xu(a,t))===di?7:0|e[re],u=Pu(o,s),d=!(4&u);if(d){let h=0,p=0;for(;h<e.length;h++){let f=r(e[h]);f!=null&&(e[p++]=f)}p<h&&(e.length=p),r=-513&u|4,u=r&=-1025,u&=-4097}return u!==o&&(ut(e,u),2&u&&Object.freeze(e)),Cm(e,u,a,s,t,i,d,n)}function Cm(e,t,r,i,n,a,s,o){var u=t,d=yn(t);return d&&a===2&&(e=nr(e),u=0,t=Ci(t,i),i=ot(r,i,n,e),d=!1),d||(a===1||a===4&&(2&t||!(16&t)&&32&i)?((t|=!e.length||s&&!(4096&t)||32&i&&!(4096&t||16&t)?2:256)!==u&&ut(e,t),Object.freeze(e)):(o||(t|=16),t!==u&&ut(e,t))),2&t||!(4096&t||16&t)||ci(r,i),e}function Xu(e,t,r){return e=kr(e,t,r),Array.isArray(e)?e:di}function yn(e){return!!(2&e)&&!!(4&e)||!!(256&e)}function Om(e){return Is(e,!0)}function Rm(e){e=nr(e);for(let t=0;t<e.length;t++){let r=e[t]=nr(e[t]);Array.isArray(r[1])&&(r[1]=kn(r[1]))}return ta(e)}function la(e,t,r,i){Di(e),ot(e=e.B,0|e[re],t,(i==="0"?Number(r)===0:r===i)?void 0:r)}function hi(e,t,r){if(2&t)throw Error();var i=Tn(t),n=Xu(e,r,i),a=n===di?7:0|n[re],s=Pu(a,t);return(2&s||yn(s)||16&s)&&(s===a||yn(s)||ut(n,s),n=nr(n),a=0,s=Ci(s,t),ot(e,t,r,n,i)),(s&=-13)!==a&&ut(n,s),n}function zm(e,t){return Zu(Yu(e=e.B),e,void 0,t)}function Yu(e){if(En)return e[jn]??(e[jn]=new Map);if(jn in e)return e[jn];var t=new Map;return Object.defineProperty(e,jn,{value:t}),t}function Bm(e,t,r,i,n){var a=Yu(e),s=Zu(a,e,t,r,n);return s!==i&&(s&&(t=ot(e,t,s,void 0,n)),a.set(r,i)),t}function Zu(e,t,r,i,n){var a=e.get(i);if(a!=null)return a;a=0;for(let s=0;s<i.length;s++){let o=i[s];kr(t,o,n)!=null&&(a!==0&&(r=ot(t,r,a,void 0,n)),a=o)}return e.set(i,a),a}function Qu(e,t,r){var i=0|e[re],n=Tn(i),a=kr(e,r,n);if(mn(a)){if(!xt(a))return An(a),a.B;var s=a.B}else Array.isArray(a)&&(s=a,2&i&&kn(s));if(s){let o=0|s[re];2&o&&(s=In(s,o))}return(s=Ai(s,t))!==a&&ot(e,i,r,s,n),s}function j$(e,t,r,i,n){var a=!1;if(i=(function(s,o,u,d){return kr(s,o,u,d)})(e,i,n,s=>{var o=qu(s,r,!1,t);return a=o!==s&&o!=null,o}),i!=null)return a&&!xt(i)&&ci(e,t),i}function Be(e,t,r,i){var n=e.B,a=0|n[re];if((t=j$(n,a,t,r,i))==null)return t;if(!xt(e,a=0|n[re])){let s=Hu(t);s!==t&&(An(e)&&(a=0|(n=e.B)[re]),ci(n,a=ot(n,a,r,t=s,i)))}return t}function Nm(e,t,r,i,n,a,s,o){a=a&&a!==4?a!==1&&(e?xt(e,r):2&r)?1:a:4,s=!!s||a===3;var u=!!o&&!(e?xt(e,r):2&r);(a===2||u)&&e&&An(e)&&(r=0|(t=e.B)[re]);var d=(e=Xu(t,n))===di?7:0|e[re],h=Pu(d,r);if(o=!(4&h)){var p=e,f=r;let g=!!(2&h);g&&(f|=2);let y=!g,b=!0,E=0,v=0;for(;E<p.length;E++){let w=qu(p[E],i,!1,f);if(w instanceof i){if(!g){let k=xt(w);y&&=!k,b&&=k}p[v++]=w}}v<E&&(p.length=v),h|=4,h=b?-4097&h:4096|h,h=y?8|h:-9&h}if(h!==d&&(ut(e,h),2&h&&Object.freeze(e)),u&&!(8&h||!e.length&&(a===1||a===4&&(2&h||!(16&h)&&32&r)))){for(yn(h)&&(e=nr(e),h=Ci(h,r),r=ot(t,r,n,e)),i=e,u=h,d=0;d<i.length;d++)(p=i[d])!==(h=Hu(p))&&(i[d]=h);u|=8,ut(e,h=u=i.length?4096|u:-4097&u)}return Cm(e,h,t,r,n,a,o,s)}function Li(e,t,r){var i=e.B;return Nm(e,i,0|i[re],t,r,void 0,!1,!0)}function Mm(e){return e==null&&(e=void 0),e}function se(e,t,r,i,n){return ge(e,r,i=Mm(i),n),i&&!xt(i)&&ci(e.B),e}function ir(e,t,r,i){e:{var n=i=Mm(i);Di(e);let a=e.B,s=0|a[re];if(n==null){let o=Yu(a);if(Zu(o,a,s,r)!==t)break e;o.set(r,0)}else s=Bm(a,s,r,t);ot(a,s,t,n)}return i&&!xt(i)&&ci(e.B),e}function mu(e,t,r){Di(e);var i=e.B,n=0|i[re];if(r==null)ot(i,n,t);else{var a=r===di?7:0|r[re],s=a,o=yn(a),u=o||Object.isFrozen(r),d=!0,h=!0;for(let f=0;f<r.length;f++){var p=r[f];o||(p=xt(p),d&&=!p,h&&=p)}o||(a=d?13:5,a=h?-4097&a:4096|a),u&&a===s||(r=nr(r),s=0,a=Ci(a,n)),a!==s&&ut(r,a),n=ot(i,n,t,r),2&a||!(4096&a||16&a)||ci(i,n)}return e}function Ci(e,t){return-273&(2&t?2|e:-3&e)}function ia(e,t,r,i){Di(e);var n=e.B;e=Nm(e,n,0|n[re],r,t,2,!0),i=i??new r,e.push(i),t=r=e===di?7:0|e[re],(i=xt(i))?(r&=-9,e.length===1&&(r&=-4097)):r|=4096,r!==t&&ut(e,r),i||ci(n)}function Xt(e,t,r){return Mi(je(e,t,r))}function $t(e,t){return je(e,t,void 0,Bt)??0}function gu(e,t,r,i){return Be(e,t,r=zm(e,i)===r?r:-1,void 0)}function yu(e,t){la(e,3,t==null?t:ds(t),!1)}function Tr(e,t,r){if(r!=null){if(typeof r!="number"||!ua(r))throw ea("int32");r|=0}ge(e,t,r)}function eu(e,t,r){return ge(e,t,r==null?r:wm(r))}function es(e,t,r){return ge(e,t,r==null?r:(function(i){if(!Sn(i))throw ea("uint64");switch(typeof i){case"string":var n=ui(Number(i));return ar(n)&&n>=0?i=dt(n):((n=i.indexOf("."))!==-1&&(i=i.substring(0,n)),i=Bi()?dt(hu(64,BigInt(i))):dt(bm(i))),i;case"bigint":return dt(hu(64,i));default:return i>=0&&ar(i)||((i=ui(i))>=0&&ar(i)?i=String(i):(Ni(i),i=gn(Oe,De))),dt(i)}})(r))}function ue(e,t,r){ge(e,t,r==null?r:ym(r))}function un(e,t,r){la(e,t,r==null?r:ym(r),0)}function Nt(e,t,r){la(e,t,Pr(r),"")}function fs(e,t,r){{Di(e);let s=e.B,o=0|s[re];if(r==null)ot(s,o,t);else{var i=e=r===di?7:0|r[re],n=yn(e),a=n||Object.isFrozen(r);for(n||(e=0),a||(r=nr(r),i=0,e=Ci(e,o),a=!1),e|=5,e|=(4&e?512&e?512:1024&e?1024:0:void 0)??1024,n=0;n<r.length;n++){let u=r[n],d=Em(u);Object.is(u,d)||(a&&(r=nr(r),i=0,e=Ci(e,o),a=!1),r[n]=d)}e!==i&&(a&&(r=nr(r),e=Ci(e,o)),ut(r,e)),ot(s,o,t,r)}}}function zs(e,t,r){Di(e),Ti(e,t,vt,2,!0).push(Em(r))}var sn=class{constructor(e,t,r){if(this.buffer=e,r&&!t)throw Error();this.h=t}};function Bs(e,t){if(typeof e=="string")return new sn(am(e),t);if(Array.isArray(e))return new sn(new Uint8Array(e),t);if(e.constructor===Uint8Array)return new sn(e,!1);if(e.constructor===ArrayBuffer)return e=new Uint8Array(e),new sn(e,!1);if(e.constructor===xr)return t=Lu(e)||new Uint8Array(0),new sn(t,!0,e);if(e instanceof Uint8Array)return e=e.constructor===Uint8Array?e:new Uint8Array(e.buffer,e.byteOffset,e.byteLength),new sn(e,!1);throw Error()}function Ju(e,t){var r=0,i=0,n=0,a=e.i,s=e.h;do{var o=a[s++];r|=(127&o)<<n,n+=7}while(n<32&&128&o);if(n>32)for(i|=(127&o)>>4,n=3;n<32&&128&o;n+=7)i|=(127&(o=a[s++]))<<n;if(Oi(e,s),!(128&o))return t(r>>>0,i>>>0);throw Error()}function el(e){for(var t=0,r=e.h,i=r+10,n=e.i;r<i;){let a=n[r++];if(t|=a,!(128&a))return Oi(e,r),!!(127&t)}throw Error()}function Wr(e){var t=e.i,r=e.h,i=t[r++],n=127&i;if(128&i&&(n|=(127&(i=t[r++]))<<7,128&i&&(n|=(127&(i=t[r++]))<<14,128&i&&(n|=(127&(i=t[r++]))<<21,128&i&&(n|=(i=t[r++])<<28,128&i&&128&t[r++]&&128&t[r++]&&128&t[r++]&&128&t[r++]&&128&t[r++])))))throw Error();return Oi(e,r),n}function Sr(e){return Wr(e)>>>0}function ms(e){return Ju(e,gm)}function _u(e){var t=e.i,r=e.h,i=t[r],n=t[r+1],a=t[r+2];return t=t[r+3],Oi(e,e.h+4),(i|n<<8|a<<16|t<<24)>>>0}function gs(e){var t=_u(e);e=2*(t>>31)+1;var r=t>>>23&255;return t&=8388607,r==255?t?NaN:e*(1/0):r==0?1401298464324817e-60*e*t:e*Math.pow(2,r-150)*(t+8388608)}function H$(e){return Wr(e)}function Oi(e,t){if(e.h=t,t>e.l)throw Error()}function Dm(e,t){if(t<0)throw Error();var r=e.h;if((t=r+t)>e.l)throw Error();return e.h=t,r}function Lm(e,t){if(t==0)return Ri();var r=Dm(e,t);return e.ga&&e.u?r=e.i.subarray(r,r+t):(e=e.i,r=r===(t=r+t)?new Uint8Array(0):S$?e.slice(r,t):new Uint8Array(e.subarray(r,t))),r.length==0?Ri():new xr(r,pn)}var K$=class{constructor(e,t,r,i){this.i=null,this.u=!1,this.h=this.l=this.o=0,this.init(e,t,r,i)}init(e,t,r,{ga:i=!1,ma:n=!1}={}){this.ga=i,this.ma=n,e&&(e=Bs(e,this.ma),this.i=e.buffer,this.u=e.h,this.o=t||0,this.l=r!==void 0?this.o+r:this.i.length,this.h=this.o)}clear(){this.i=null,this.u=!1,this.h=this.l=this.o=0,this.ga=!1}},Yp=[],_n=0;function Pm(e,t,r,i){if(ys.length){let n=ys.pop();return n.A(i),n.h.init(e,t,r,i),n}return new X$(e,t,r,i)}function Um(e){e.h.clear(),e.l=-1,e.i=-1,ys.length<100&&ys.push(e)}function Fm(e){var t=e.h;if(t.h==t.l)return!1;e.o=e.h.h;var r=Sr(e.h);if(t=r>>>3,!((r&=7)>=0&&r<=5)||t<1)throw Error();return e.l=t,e.i=r,!0}function ts(e){try{switch(e.i){case 0:e.i!=0?ts(e):el(e.h);break;case 1:var t=e.h;Oi(t,t.h+8);break;case 2:if(e.i!=2)ts(e);else{var r=Sr(e.h),i=e.h;Oi(i,i.h+r)}break;case 5:var n=e.h;Oi(n,n.h+4);break;case 3:Gm();let a=e.l;try{for(;;){if(!Fm(e))throw Error();if(e.i==4){if(e.l!=a)throw Error();break}ts(e)}}catch(s){throw s instanceof RangeError?new SyntaxError:s}finally{_n>0&&_n--}break;default:throw Error()}}catch(a){throw a instanceof RangeError?new SyntaxError:a}}function Gm(){if(_n>=100)throw new SyntaxError;_n++}function da(e,t,r){var i=e.h.l,n=Sr(e.h),a=(n=e.h.h+n)-i;if(a<=0&&(e.h.l=n,r(t,e,void 0,void 0,void 0),a=n-e.h.h),a)throw Error();return e.h.h=n,e.h.l=i,t}function tl(e){var t=Sr(e.h),r=Dm(e=e.h,t);if(e=e.i,l$){var i,n=e;(i=Zo)||(i=Zo=new TextDecoder("utf-8",{fatal:!0})),t=r+t,n=r===0&&t===n.length?n:n.subarray(r,t);try{var a=i.decode(n)}catch(o){if(Ka===void 0){try{i.decode(new Uint8Array([128]))}catch{}try{i.decode(new Uint8Array([97])),Ka=!0}catch{Ka=!1}}throw!Ka&&(Zo=void 0),o}}else{t=(a=r)+t,r=[];let o,u=null;for(;a<t;){var s=e[a++];s<128?r.push(s):s<224?a>=t?xi():(o=e[a++],s<194||(192&o)!=128?(a--,xi()):r.push((31&s)<<6|63&o)):s<240?a>=t-1?xi():(o=e[a++],(192&o)!=128||s===224&&o<160||s===237&&o>=160||(192&(i=e[a++]))!=128?(a--,xi()):r.push((15&s)<<12|(63&o)<<6|63&i)):s<=244?a>=t-2?xi():(o=e[a++],(192&o)!=128||o-144+(s<<28)>>30||(192&(i=e[a++]))!=128||(192&(n=e[a++]))!=128?(a--,xi()):(s=(7&s)<<18|(63&o)<<12|(63&i)<<6|63&n,s-=65536,r.push(55296+(s>>10&1023),56320+(1023&s)))):xi(),r.length>=8192&&(u=Dp(u,r),r.length=0)}a=Dp(u,r)}return a}function rl(e){var t=Sr(e.h);return Lm(e.h,t)}function ca(e,t,r){var i=Sr(e.h);for(i=e.h.h+i;e.h.h<i;)r.push(t(e.h))}var X$=class{constructor(e,t,r,i){if(Yp.length){let n=Yp.pop();n.init(e,t,r,i),e=n}else e=new K$(e,t,r,i);this.h=e,this.o=this.h.h,this.i=this.l=-1,this.A(i)}A({ra:e=!1}={}){this.ra=e}},ys=[];function Y$(e){return new _s(4294967295&e,Math.floor(e/4294967296))}function Zp(e){return e?/^\d+$/.test(e)?(oa(e),new _s(Oe,De)):null:Z$||=new _s(0,0)}var Z$,_s=class{constructor(e,t){this.i=e>>>0,this.h=t>>>0}};function Q$(e){return new ws(4294967295&e,Math.floor(e/4294967296))}function Vm(e){return e?/^-?\d+$/.test(e)?(oa(e),new ws(Oe,De)):null:J$||=new ws(0,0)}var J$,Qp,Jp,ef,tu,tf,Hn,Za,ws=class{constructor(e,t){this.i=e>>>0,this.h=t>>>0}};function Wm(e,t,r){return typeof BigInt64Array<"u"?(Hn||(Hn=new BigInt64Array(1),Za=new Uint32Array(Hn.buffer),Hn[0]=BigInt(1),tf=Za[0]===1),Hn[0]=e,new t(Za[e=tf?0:1],Za[1-e])):(tu||(Qp=BigInt(Number.MIN_SAFE_INTEGER),Jp=BigInt(Number.MAX_SAFE_INTEGER),ef=BigInt(4294967295),tu=BigInt(32)),e>=Qp&&e<=Jp?r(Number(e)):(e=BigInt.asUintN(64,e),new t(Number(e&ef),Number(e>>tu))))}function Gr(e,t,r){for(;r>0||t>127;)e.h.push(127&t|128),t=(t>>>7|r<<25)>>>0,r>>>=7;e.h.push(t)}function Cn(e,t){for(;t>127;)e.h.push(127&t|128),t>>>=7;e.h.push(t)}function ha(e,t){if(t>=0)Cn(e,t);else{for(let r=0;r<9;r++)e.h.push(127&t|128),t>>=7;e.h.push(1)}}function ex(e,t){oa(t),(function(r){var i=De>>31;r(Oe<<1^i,(De<<1|Oe>>>31)^i)})((r,i)=>{Gr(e,r>>>0,i>>>0)})}function na(e,t){e.h.push(t>>>0&255),e.h.push(t>>>8&255),e.h.push(t>>>16&255),e.h.push(t>>>24&255)}var tx=class{constructor(){this.h=[]}length(){return this.h.length}end(){var e=this.h;return this.h=[],e}};function wn(e,t){t.length!==0&&(e.l.push(t),e.i+=t.length)}function kt(e,t,r){Cn(e.h,8*t+r)}function il(e,t){return kt(e,t,2),t=e.h.end(),wn(e,t),t.push(e.i),t}function nl(e,t){var r=t.pop();for(r=e.i+e.h.length()-r;r>127;)t.push(127&r|128),r>>>=7,e.i++;t.push(r),e.i++}function qm(e,t,r){if(r!=null)switch(kt(e,t,0),typeof r){case"number":e=e.h,Ni(r),Gr(e,Oe,De);break;case"bigint":r=Wm(r,ws,Q$),Gr(e.h,r.i,r.h);break;default:r=Vm(r),Gr(e.h,r.i,r.h)}}function pa(e,t,r){kt(e,t,2),Cn(e.h,r.length),wn(e,e.h.end()),wn(e,r)}function vs(e,t,r,i){r!=null&&(t=il(e,t),i(r,e),nl(e,t))}var rx=class{constructor(){this.l=[],this.i=0,this.h=new tx}};function jm(e){typeof e=="string"&&Vm(e)}function Yt(){var e=class{constructor(){throw Error()}};return Object.setPrototypeOf(e,e.prototype),e}var al=Yt(),Hm=Yt(),sl=Yt(),Ns=Yt(),ol=Yt(),Ms=Yt(),ix=Yt(),nx=Yt(),Ds=Yt(),ax=Yt(),Ls=Yt(),ul=Yt();function Ir(e,t,r){var i=e.B;Er&&Er in i&&(i=i[Er])&&delete i[t.h],t.i?t.u(e,t.i,t.h,r,t.l):t.u(e,t.h,r,t.l)}var q=class{constructor(e,t){this.B=Tm(e,t,void 0,2048)}toJSON(){return km(this)}u(){var e=Xx,t=this.B,r=e.h,i=Er;return En&&i&&t[i]?.[r]!=null&&fn(_$,3),e.i?e.o(this,e.i,e.h,e.l):e.o(this,e.h,e.defaultValue,e.l)}clone(){var e=this.B,t=0|e[re];return Ku(this,e,t)?ju(this,e,!0):new this.constructor(In(e,t,!1))}};q.prototype[um]=cm,q.prototype.toString=function(){return this.B.toString()};var On=class{constructor(e,t,r){this.h=e,this.i=t,e=al,this.l=!!e&&r===e||!1}};function Ps(e,t){return new On(e,t,al)}function Km(e,t,r,i,n){vs(e,r,Qm(t,i),n)}var Xm,Ym,sx=Ps(function(e,t,r,i,n){return e.i===2&&(da(e,Qu(t,i,r),n),!0)},Km),ox=Ps(function(e,t,r,i,n){return e.i===2&&(da(e,Qu(t,i,r),n),!0)},Km),Us=Symbol(),Fs=Symbol(),wu=Symbol(),rf=Symbol(),nf=Symbol();function Pi(e,t,r,i){var n=i[e];if(n)return n;(n={}).Ea=i,n.da=(function(p){switch(typeof p){case"boolean":return F$||=[0,void 0,!0];case"number":return p>0?void 0:p===0?G$||=[0,void 0]:[-p,void 0];case"string":return[0,p];case"object":return p}})(i[0]);var a=i[1],s=1;a&&a.constructor===Object&&(n.ja=a,typeof(a=i[++s])=="function"&&a.length>0&&(n.wa=!0,Xm??=a,Ym??=i[s+1],a=i[s+=2]));for(var o={};a&&Array.isArray(a)&&a.length&&typeof a[0]=="number"&&a[0]>0;){for(var u=0;u<a.length;u++)o[a[u]]=a;a=i[++s]}for(u=1;a!==void 0;){let p;typeof a=="number"&&(u+=a,a=i[++s]);var d=void 0;if(a instanceof On?p=a:(p=sx,s--),p?.l){a=i[++s],d=i;var h=s;typeof a=="function"&&(a=a(),d[h]=a),d=a}for(h=u+1,typeof(a=i[++s])=="number"&&a<0&&(h-=a,a=i[++s]);u<h;u++){let f=o[u];d?r(n,u,p,d,f):t(n,u,p,f)}}return i[e]=n}function Zm(e){return Array.isArray(e)?e[0]instanceof On?e:[ox,e]:[e,void 0]}function Qm(e,t){return e instanceof q?e.B:Array.isArray(e)?Ai(e,t):void 0}function ll(e,t,r,i){var n=r.h;e[t]=i?(a,s,o)=>n(a,s,o,i):n}function dl(e,t,r,i,n){var a,s,o=r.h;e[t]=(u,d,h)=>o(u,d,h,s||=Pi(Fs,ll,dl,i).da,a||=cl(i),n)}function cl(e){var t=e[wu];if(t!=null)return t;var r=Pi(Fs,ll,dl,e);return t=r.wa?(i,n)=>Xm(i,n,r):(i,n)=>{e:{Gm();try{for(;Fm(n)&&n.i!=4;){let f=n.l,g=r[f];if(g==null){let y=r.ja;if(y){let b=y[f];if(b){let E=lx(b);E!=null&&(g=r[f]=E)}}}if(g==null||!g(n,i,f)){var a=n;let y=a.o;if(ts(a),a.ra)var s=void 0;else{let b=a.h.h-y;a.h.h=y,s=Lm(a.h,b)}a=void 0;var o=i,u=f,d=s;d&&((a=o[Er]??(o[Er]=new fu))[u]??(a[u]=[])).push(d)}}let p=Os(i);p&&(p.h=r.Ea[nf]);var h=!0;break e}catch(p){throw p instanceof RangeError?new SyntaxError:p}finally{_n>0&&_n--}h=void 0}return h},e[wu]=t,e[nf]=ux.bind(e),t}function ux(e,t,r,i){var n=this[Fs],a=this[wu],s=Ai(void 0,n.da),o=Os(e);if(o){var u=!1,d=n.ja;if(d){if(n=(h,p,f)=>{if(f.length!==0)if(d[p])for(let g of f){h=Pm(g);try{u=!0,a(s,h)}finally{Um(h)}}else i?.(e,p,f)},t==null)ps(o,n);else if(o!=null){let h=o[t];h&&n(o,t,h)}if(u){let h=0|e[re];if(2&h&&2048&h&&!r?.lb)throw Error();let p=Tn(h),f=(g,y)=>{if(kr(e,g,p)!=null){if(r?.kb===1)return;throw Error()}y!=null&&(h=ot(e,h,g,y,p)),delete o[g]};t==null?hm(s,0|s[re],(g,y)=>{f(g,y)}):f(t,kr(s,t,p))}}}}function lx(e){var t=(e=Zm(e))[0].h;if(e=e[1]){let r=cl(e),i=Pi(Fs,ll,dl,e).da;return(n,a,s)=>t(n,a,s,i,r)}return t}function Gs(e,t,r){e[t]=r.i}function Vs(e,t,r,i){var n,a,s=r.i;e[t]=(o,u,d)=>s(o,u,d,a||=Pi(Us,Gs,Vs,i).da,n||=Jm(i))}function Jm(e){var t=e[rf];if(!t){let r=Pi(Us,Gs,Vs,e);t=(i,n)=>e1(i,n,r),e[rf]=t}return t}function e1(e,t,r){hm(e,0|e[re],(i,n)=>{if(n!=null){var a=(function(s,o){var u=s[o];if(u)return u;if((u=s.ja)&&(u=u[o])){var d=(u=Zm(u))[0].i;if(u=u[1]){let h=Jm(u),p=Pi(Us,Gs,Vs,u).da;u=s.wa?Ym(p,h):(f,g,y)=>d(f,g,y,p,h)}else u=d;return s[o]=u}})(r,i);a?a(t,n,i):i<500||fn(lu,3)}}),(e=Os(e))&&ps(e,(i,n,a)=>{for(wn(t,t.h.end()),i=0;i<a.length;i++)wn(t,Lu(a[i])||new Uint8Array(0))})}var dx=dt(0);function jr(e,t,r){if(Array.isArray(t)){var i=0|t[re];if(4&i)return t;for(var n=0,a=0;n<t.length;n++){let s=e(t[n]);s!=null&&(t[a++]=s)}return a<n&&(t.length=a),e=1|i,r&&(e=-1537&e|4),e!==i&&ut(t,e),r&&2&e&&Object.freeze(t),t}}var t1=(e,t)=>{var r=new rx;e1(e.B,r,Pi(Us,Gs,Vs,t)),wn(r,r.h.end()),e=new Uint8Array(r.i);var i=(t=r.l).length,n=0;for(let a=0;a<i;a++){let s=t[a];e.set(s,n),n+=s.length}return r.l=[e],e};function at(e,t,r){return new On(e,t,r)}function Hr(e,t,r){return new On(e,t,r)}function ht(e,t,r){ot(e,0|e[re],t,r,Tn(0|e[re]))}var cx=Ps(function(e,t,r,i,n){if(e.i!==2)return!1;if(e=nr(e=da(e,Ai([void 0,void 0],i),n)),n=Tn(i=0|t[re]),2&i)throw Error();var a=kr(t,r,n);if(a instanceof Vr)2&a.N?((a=a.fa()).push(e),ot(t,i,r,a,n)):a.fb(e);else if(Array.isArray(a)){var s=0|a[re];8192&s||ut(a,s|=8192),2&s&&ot(t,i,r,a=Rm(a),n),a.push(e)}else ot(t,i,r,ta([e]),n);return!0},function(e,t,r,i,n){if(t instanceof Vr)t.forEach((a,s)=>{vs(e,r,Ai([s,a],i),n)});else if(Array.isArray(t)){for(let a=0;a<t.length;a++){let s=t[a];Array.isArray(s)&&vs(e,r,Ai(s,i),n)}ta(t)}});function r1(e,t,r){(t=Bt(t))!=null&&(kt(e,r,5),e=e.h,Uu(t),na(e,Oe))}function hl(e,t,r){(t=Wu(t))!=null&&(jm(t),qm(e,r,t))}function i1(e,t,r){(t=Mi(t))!=null&&t!=null&&(kt(e,r,0),ha(e.h,t))}function n1(e,t,r){(t=t==null||typeof t=="boolean"?t:typeof t=="number"?!!t:void 0)!=null&&(kt(e,r,0),e.h.h.push(t?1:0))}function a1(e,t,r){(t=vt(t))!=null&&pa(e,r,tm(t))}function s1(e,t,r,i,n){vs(e,r,Qm(t,i),n)}function pl(e,t,r){(t=xm(t))!=null&&pa(e,r,Bs(t,!0).buffer)}function o1(e,t,r){(t=_m(t))!=null&&t!=null&&(kt(e,r,0),Cn(e.h,t))}function u1(e,t,r){(t=Mi(t))!=null&&(t=parseInt(t,10),kt(e,r,0),ha(e.h,t))}function l1(e,t,r){return(e.i===5||e.i===2)&&(t=hi(t,0|t[re],r),e.i==2?ca(e,gs,t):t.push(gs(e.h)),!0)}function d1(e,t,r){return e.i===0&&(ht(t,r,ms(e.h)),!0)}function c1(e,t,r){return(e.i===0||e.i===2)&&(t=hi(t,0|t[re],r),e.i==2?ca(e,Wr,t):t.push(Wr(e.h)),!0)}function h1(e,t,r){return e.i===2&&(ht(t,r,(e=rl(e))===Ri()?void 0:e),!0)}var af=at(function(e,t,r){if(e.i!==1)return!1;var i=e.h;e=_u(i);var n=_u(i);i=2*(n>>31)+1;var a=n>>>20&2047;return e=4294967296*(1048575&n)+e,ht(t,r,a==2047?e?NaN:i*(1/0):a==0?5e-324*i*e:i*Math.pow(2,a-1075)*(e+4503599627370496)),!0},function(e,t,r){(t=Bt(t))!=null&&(kt(e,r,1),e=e.h,(r=fm||=new DataView(new ArrayBuffer(8))).setFloat64(0,+t,!0),Oe=r.getUint32(0,!0),De=r.getUint32(4,!0),na(e,Oe),na(e,De))},ax),Je=at(function(e,t,r){return e.i===5&&(ht(t,r,gs(e.h)),!0)},r1,Ds),hx=Hr(l1,function(e,t,r){if((t=jr(Bt,t,!0))!=null)for(let s=0;s<t.length;s++){var i=e,n=r,a=t[s];a!=null&&(kt(i,n,5),i=i.h,Uu(a),na(i,Oe))}},Ds),fl=Hr(l1,function(e,t,r){if((t=jr(Bt,t,!0))!=null&&t.length){kt(e,r,2),Cn(e.h,4*t.length);for(let i=0;i<t.length;i++)r=e.h,Uu(t[i]),na(r,Oe)}},Ds),p1=at(function(e,t,r){return e.i===5&&(ht(t,r,(e=gs(e.h))===0?void 0:e),!0)},r1,Ds),Kn=at(function(e,t,r){return d1(e,t,r)},hl,Ms),We=at(function(e,t,r){return d1(e,t,r)},hl,Ms),px=Hr(function(e,t,r){return e.i!==0&&e.i!==2?e=!1:(t=hi(t,0|t[re],r),e.i==2?ca(e,ms,t):t.push(ms(e.h)),e=!0),e},function(e,t,r){if((t=jr(Wu,t,!1))!=null)for(let i=0;i<t.length;i++)qm(e,r,t[i])},Ms),rs=at(function(e,t,r){return e.i!==0?t=!1:(ht(t,r,(e=ms(e.h))===dx?void 0:e),t=!0),t},hl,Ms),bs=at(function(e,t,r){return e.i!==0?e=!1:(ht(t,r,Ju(e.h,I$)),e=!0),e},function(e,t,r){if((t=O$(t))!=null&&(typeof t=="string"&&Zp(t),t!=null))switch(kt(e,r,0),typeof t){case"number":e=e.h,Ni(t),Gr(e,Oe,De);break;case"bigint":r=Wm(t,_s,Y$),Gr(e.h,r.i,r.h);break;default:r=Zp(t),Gr(e.h,r.i,r.h)}},ix),ve=at(function(e,t,r){return e.i===0&&(ht(t,r,Wr(e.h)),!0)},i1,Ns),sf=Hr(c1,function(e,t,r){if((t=jr(Mi,t,!0))!=null)for(let s=0;s<t.length;s++){var i=e,n=r,a=t[s];a!=null&&(kt(i,n,0),ha(i.h,a))}},Ns),Rn=Hr(c1,function(e,t,r){if((t=jr(Mi,t,!0))!=null&&t.length){r=il(e,r);for(let i=0;i<t.length;i++)ha(e.h,t[i]);nl(e,r)}},Ns),Si=at(function(e,t,r){return e.i===0&&(ht(t,r,(e=Wr(e.h))===0?void 0:e),!0)},i1,Ns),de=at(function(e,t,r){return e.i===0&&(ht(t,r,el(e.h)),!0)},n1,Hm),oi=at(function(e,t,r){return e.i===0&&(ht(t,r,(e=el(e.h))===!1?void 0:e),!0)},n1,Hm),lt=Hr(function(e,t,r){return e.i===2&&(e=tl(e),hi(t,0|t[re],r).push(e),!0)},function(e,t,r){if((t=jr(vt,t,!0))!=null)for(let s=0;s<t.length;s++){var i=e,n=r,a=t[s];a!=null&&pa(i,n,tm(a))}},sl),Dr=at(function(e,t,r){return e.i===2&&(ht(t,r,(e=tl(e))===""?void 0:e),!0)},a1,sl),G=at(function(e,t,r){return e.i===2&&(ht(t,r,tl(e)),!0)},a1,sl),Ve=(function(e,t,r=al){return new On(e,t,r)})(function(e,t,r,i,n){return e.i===2&&(i=Ai(void 0,i),hi(t,0|t[re],r).push(i),da(e,i,n),!0)},function(e,t,r,i,n){if(Array.isArray(t)){for(let a=0;a<t.length;a++)s1(e,t[a],r,i,n);1&(e=0|t[re])||ut(t,1|e)}}),ke=Ps(function(e,t,r,i,n,a){if(e.i!==2)return!1;var s=0|t[re];return Bm(t,s,a,r,Tn(s)),da(e,t=Qu(t,i,r),n),!0},s1),ln=at(function(e,t,r){return e.i===2&&(ht(t,r,rl(e)),!0)},pl,Ls),f1=Hr(function(e,t,r){return e.i===2&&(e=rl(e),hi(t,0|t[re],r).push(e),!0)},function(e,t,r){if((t=jr(xm,t,!1))!=null)for(let s=0;s<t.length;s++){var i=e,n=r,a=t[s];a!=null&&pa(i,n,Bs(a,!0).buffer)}},Ls),m1=at(function(e,t,r){return e.i===0&&(ht(t,r,Sr(e.h)),!0)},o1,ol),fx=Hr(function(e,t,r){return(e.i===0||e.i===2)&&(t=hi(t,0|t[re],r),e.i==2?ca(e,Sr,t):t.push(Sr(e.h)),!0)},function(e,t,r){if((t=jr(_m,t,!0))!=null)for(let s=0;s<t.length;s++){var i=e,n=r,a=t[s];a!=null&&(kt(i,n,0),Cn(i.h,a))}},ol),mx=at(function(e,t,r){return e.i===0&&(ht(t,r,(e=Sr(e.h))===0?void 0:e),!0)},o1,ol),J=at(function(e,t,r){return e.i===0&&(ht(t,r,Wr(e.h)),!0)},u1,ul),is=at(function(e,t,r){return e.i===0&&(ht(t,r,(e=Wr(e.h))===0?void 0:e),!0)},u1,ul),gx=at(function(e,t,r){return e.i!==0?e=!1:(ht(t,r,(function(i){return Ju(i,(n,a)=>{var s=-(1&n);return gm(n=(n>>>1|a<<31)^s,a>>>1^s)})})(e.h)),e=!0),e},function(e,t,r){if((t=Wu(t))!=null&&(jm(t),t!=null))switch(kt(e,r,0),typeof t){case"number":e=e.h,t=(r=t)<0,cu(r=2*Math.abs(r)),r=Oe;let i=De;t&&(r==0?i==0?i=r=4294967295:(i--,r=4294967295):r--),Gr(e,Oe=r,De=i);break;case"bigint":e=e.h,t=t<<BigInt(1)^t>>BigInt(63),Oe=Number(BigInt.asUintN(32,t)),De=Number(BigInt.asUintN(32,t>>BigInt(32))),Gr(e,Oe,De);break;default:ex(e.h,t)}},nx),vu=class{constructor(t,r){var i=Dt;this.h=t,this.i=r,this.o=Be,this.u=se,this.defaultValue=void 0,this.l=i.ib!=null?pm:void 0}register(){Ss(this)}};function Ar(e,t){return new vu(e,t)}function pi(e,t){return(r,i)=>{e:{let a={ma:!0};i&&Object.assign(a,i),r=Pm(r,void 0,void 0,a);try{let s=new e,o=s.B;cl(t)(o,r);var n=s;break e}catch(s){throw s instanceof RangeError?new SyntaxError:s}finally{Um(r)}n=void 0}return n}}function ml(e){return t=>t1(t,e)}function fa(e){return function(){return t1(this,e)}}var yx=[0,ln,f1,de,G],_x=[0,Dr,[0,is,[0,rs,Si],is,-1,[0,J],is,-1],at(h1,pl,Ls)],ru,of=class extends q{constructor(e){super(e)}},uf=[0,Dr,at(h1,function(e,t,r){if(t!=null){if(t instanceof q){let i=t.mb;return void(i?(t=i(t),t!=null&&pa(e,r,Bs(t,!0).buffer)):fn(lu,3))}if(Array.isArray(t))return void fn(lu,3)}pl(e,t,r)},Ls)],wx=[0,1,[0,12,ve,10,de],[0,7,[0,ve,-1]]],lf=globalThis.trustedTypes,vx=class{constructor(e){this.h=e}toString(){return this.h+""}};function df(e){var t;return ru===void 0&&(ru=(function(){var r=null;if(!lf)return r;try{let i=n=>n;r=lf.createPolicy("goog#html",{createHTML:i,createScript:i,createScriptURL:i})}catch{}return r})()),e=(t=ru)?t.createScriptURL(e):e,new vx(e)}function Ei(e,...t){if(t.length===0)return df(e[0]);var r=e[0];for(let i=0;i<t.length;i++)r+=encodeURIComponent(t[i])+e[i+1];return df(r)}var g1=[0,ve,J,de,-1,Rn,J,-1,de,-1],y1=[0,J,-1,de],_1=class extends q{constructor(e){super(e)}},w1=[0,de,G,de,J,-1,Hr(function(e,t,r){return(e.i===0||e.i===2)&&(t=hi(t,0|t[re],r),e.i==2?ca(e,H$,t):t.push(Wr(e.h)),!0)},function(e,t,r){if((t=jr(Mi,t,!0))!=null&&t.length){r=il(e,r);for(let i=0;i<t.length;i++)ha(e.h,t[i]);nl(e,r)}},ul),G,-1,[0,de,-1],J,de,-1,y1],bx=class extends q{constructor(e){super(e)}},$x=class extends q{constructor(e){super(e)}},v1=class extends q{constructor(e){super(e)}h(){return Im(this,9)}},b1=[0,3,de,-1,2,[0,[2],ve,ke,[0,m1]],[0,J,de,J,de,J,4,[0,de,G,-1,de,ve,-1,de],J,de,-4,J,lt,de,lt,de,-1,ve,de,-3,[0,de,ve],[0,G,ve,-1],[0,de],[0,de,-1],[0,de,ve,-1]],[0,[3,4],G,-1,ke,[0,ve],ke,[0,J,-2]],[0],G,de],$1=[0,G,-2],cf=class extends q{constructor(e){super(e)}},x1=[0],xx=class extends q{constructor(e){super(e)}},E1=[0,ve,de,1,de,-4],Dt=class extends q{constructor(e){super(e,2)}},ct={};ct[336783863]=[0,G,de,-1,ve,[0,[1,2,3,4,5,6,7,8,9],ke,x1,ke,w1,ke,$1,ke,E1,ke,g1,ke,[0,G,-2],ke,[0,G,J],ke,b1,ke,y1],[0,G],de,[0,[1,3],[2,4],ke,[0,Rn],-1,ke,[0,lt],-1,Ve,[0,G,-1]],G];var hf=[0,rs,-1,oi,-3,rs,Rn,Dr,Si,rs,-1,oi,Si,oi,-2,Dr];function He(e,t){zs(e,3,t)}function Ie(e,t){zs(e,4,t)}var Rt=class extends q{constructor(e){super(e,500)}A(e){return se(this,0,7,e)}},Jn=[-1,{}],pf=[0,G,1,Jn],ff=[0,G,lt,Jn];function Zt(e,t){ia(e,1,Rt,t)}function Ze(e,t){zs(e,10,t)}function Ne(e,t){zs(e,15,t)}var Lt=class extends q{constructor(e){super(e,500)}A(e){return se(this,0,1001,e)}},k1=[-500,Ve,[-500,Dr,-1,lt,-3,[-2,ct,de],Ve,uf,Si,-1,pf,ff,Ve,[0,Dr,oi],Dr,hf,Si,lt,987,lt],4,Ve,[-500,G,-1,[-1,{}],998,G],Ve,[-500,G,lt,-1,[-2,{},de],997,lt,-1],Si,Ve,[-500,G,lt,Jn,998,lt],lt,Si,pf,ff,Ve,[0,Dr,-1,Jn],lt,-2,hf,Dr,-1,oi,[0,oi,mx],978,Jn,Ve,uf];Lt.prototype.h=fa(k1);var Ex=pi(Lt,k1),kx=class extends q{constructor(e){super(e)}},T1=class extends q{constructor(e){super(e)}h(){return Li(this,kx,1)}},S1=[0,Ve,[0,ve,Je,G,-1]],Ws=pi(T1,S1),Tx=class extends q{constructor(e){super(e)}},Sx=class extends q{constructor(e){super(e)}},iu=class extends q{constructor(e){super(e)}l(){return Be(this,Tx,2)}h(){return Li(this,Sx,5)}},I1=pi(class extends q{constructor(e){super(e)}},[0,lt,Rn,fl,[0,J,[0,ve,-3],[0,Je,-3],[0,ve,-1,[0,Ve,[0,ve,-2]]],Ve,[0,Je,-1,G,Je]],G,-1,We,Ve,[0,ve,Je],lt,We]),Ix=class extends q{constructor(e){super(e)}},dn=pi(class extends q{constructor(e){super(e)}},[0,Ve,[0,Je,-4]]),Ax=class extends q{constructor(e){super(e)}},ma=pi(class extends q{constructor(e){super(e)}},[0,Ve,[0,Je,-4]]),Cx=class extends q{constructor(e){super(e)}},Ox=[0,ve,-1,fl,J],A1=class extends q{constructor(e){super(e)}};A1.prototype.h=fa([0,Je,-4,We]);var Rx=class extends q{constructor(e){super(e)}},zx=pi(class extends q{constructor(e){super(e)}},[0,Ve,[0,1,ve,G,S1],We]),Bx=class extends q{constructor(e){super(e)}},Nx=class extends q{constructor(e){super(e)}h(){var e=je(this,1,void 0,Om);return e??Ri()}},Mx=class extends q{constructor(e){super(e)}},ns=[1,2],Dx=pi(class extends q{constructor(e){super(e)}},[0,Ve,[0,ns,ke,[0,fl],ke,[0,ln],ve,G],We]),gl=class extends q{constructor(e){super(e)}},C1=[0,G,ve,Je,lt,-1],mf=class extends q{constructor(e){super(e)}},Lx=[0,de,-1],$s=class extends q{constructor(e){super(e)}h(){return Am(this,2,Ur)}l(){return gu(this,v1,6,Ur)}},Ur=[1,2,3,4,5,6],xs=class extends q{constructor(e){super(e)}h(){return je(this,1,void 0,Om)!=null}l(){return vt(je(this,2))!=null}},Qe=class extends q{constructor(e){super(e)}},O1=[0,ln,G,[0,ve,We,-1],[0,bs,We]],nt=[0,O1,de,[0,Ur,ke,E1,ke,w1,ke,g1,ke,x1,ke,$1,ke,b1],J],Px=ml(nt),qs=class extends q{constructor(e){super(e)}},yl=[0,nt,Je,-1,ve],Ux=Ar(502141897,qs);ct[502141897]=yl;var Fx=pi(class extends q{constructor(e){super(e)}},[0,[0,J,-1,hx,fx],Ox]),R1=class extends q{constructor(e){super(e)}},z1=class extends q{constructor(e){super(e)}},bu=[0,nt,Je,[0,nt],de],Gx=Ar(508968150,z1);ct[508968150]=[0,nt,yl,bu,Je,[0,[0,O1]]],ct[508968149]=bu;var on=class extends q{constructor(e){super(e)}l(){return Be(this,gl,2)}h(){ge(this,2)}},B1=[0,nt,C1];ct[478825465]=B1;var Vx=class extends q{constructor(e){super(e)}},N1=class extends q{constructor(e){super(e)}},_l=class extends q{constructor(e){super(e)}},wl=class extends q{constructor(e){super(e)}},M1=class extends q{constructor(e){super(e)}},gf=[0,nt,[0,nt],B1,-1],D1=[0,nt,Je,ve],vl=[0,nt,Je],L1=[0,nt,D1,vl,Je],Wx=Ar(479097054,M1);ct[479097054]=[0,nt,L1,gf],ct[463370452]=gf,ct[464864288]=D1;var qx=Ar(462713202,wl);ct[462713202]=L1,ct[474472470]=vl;var jx=class extends q{constructor(e){super(e)}},P1=class extends q{constructor(e){super(e)}},U1=class extends q{constructor(e){super(e)}},F1=class extends q{constructor(e){super(e)}},bl=[0,nt,Je,-1,ve],$u=[0,nt,Je,de];F1.prototype.h=fa([0,nt,vl,[0,nt],yl,bu,bl,$u]);var G1=class extends q{constructor(e){super(e)}},Hx=Ar(456383383,G1);ct[456383383]=[0,nt,C1];var V1=class extends q{constructor(e){super(e)}},Kx=Ar(476348187,V1);ct[476348187]=[0,nt,Lx];var W1=class extends q{constructor(e){super(e)}},yf=class extends q{constructor(e){super(e)}},q1=[0,J,-1],Xx=Ar(458105876,class extends q{constructor(e){super(e)}h(){var e=this.B,t=0|e[re],r=xt(this,t);return e=(function(i,n,a,s){var o=yf;!s&&An(i)&&(a=0|(n=i.B)[re]);var u=kr(n,2);if(i=!1,u==null){if(s)return Hp();u=[]}else if(u.constructor===Vr){if(!(2&u.N)||s)return u;u=u.fa()}else Array.isArray(u)?i=!!(2&u[re]):u=[];if(s){if(!u.length)return Hp();i||(i=!0,kn(u))}else i&&(i=!1,ta(u),u=Rm(u));return!i&&32&a&&sa(u,32),a=ot(n,a,2,s=new Vr(u,o,R$,void 0)),i||ci(n,a),s})(this,e,t,r),!r&&yf&&(e.Fa=!0),e}});ct[458105876]=[0,q1,cx,[!0,We,[0,G,-1,lt]],[0,Rn,de,J],de];var $l=class extends q{constructor(e){super(e)}},j1=Ar(458105758,$l);ct[458105758]=[0,nt,G,q1];var Yx=class extends q{constructor(e){super(e)}},Zx=class extends q{constructor(e){super(e)}},Qx=class extends q{constructor(e){super(e)}},Jx=ml([0,Ve,[0,is,Ve,[0,p1,-1],oi]]),nu=class extends q{constructor(e){super(e)}},_f=[0,p1,-1,oi],eE=class extends q{constructor(e){super(e)}},H1=class extends q{constructor(e){super(e)}},xu=[1,2];H1.prototype.h=fa([0,xu,ke,_f,ke,[0,Ve,_f]]);var K1=class extends q{constructor(e){super(e)}},tE=Ar(443442058,K1);ct[443442058]=[0,nt,G,ve,Je,lt,-1,de,Je],ct[514774813]=bl;var X1=class extends q{constructor(e){super(e)}},rE=Ar(516587230,X1);function Eu(e,t){return t=t?t.clone():new gl,e.displayNamesLocale!==void 0?ge(t,1,Pr(e.displayNamesLocale)):e.displayNamesLocale===void 0&&ge(t,1),e.maxResults!==void 0?Tr(t,2,e.maxResults):"maxResults"in e&&ge(t,2),e.scoreThreshold!==void 0?ue(t,3,e.scoreThreshold):"scoreThreshold"in e&&ge(t,3),e.categoryAllowlist!==void 0?fs(t,4,e.categoryAllowlist):"categoryAllowlist"in e&&ge(t,4),e.categoryDenylist!==void 0?fs(t,5,e.categoryDenylist):"categoryDenylist"in e&&ge(t,5),t}function Y1(e){var t=Number(e);return Number.isSafeInteger(t)?t:String(e)}function xl(e,t=-1,r=""){return{categories:e.map(i=>({index:Xt(i,1)??0??-1,score:$t(i,2)??0,categoryName:vt(je(i,3))??""??"",displayName:vt(je(i,4))??""??""})),headIndex:t,headName:r}}function iE(e){var t={classifications:Li(e,Rx,1).map(r=>xl(Be(r,T1,4)?.h()??[],Xt(r,2)??0,vt(je(r,3))??""))};return(function(r){return r==null?r:typeof r=="bigint"?(du(r)?r=Number(r):(r=Ii(64,r),r=du(r)?Number(r):String(r)),r):Sn(r)?typeof r=="number"?Vu(r):cs(r):void 0})(je(e,2,void 0,hs))!=null&&(t.timestampMs=Y1(je(e,2,void 0,hs)??Sm)),t}function Z1(e){var t=Ti(e,3,Bt),r=Ti(e,2,Mi),i=Ti(e,1,vt),n=Ti(e,9,vt),a={categories:[],keypoints:[]};for(let s=0;s<t.length;s++)a.categories.push({score:t[s],index:r[s]??-1,categoryName:i[s]??"",displayName:n[s]??""});if((t=Be(e,iu,4)?.l())&&(a.boundingBox={originX:Xt(t,1,ai)??0,originY:Xt(t,2,ai)??0,width:Xt(t,3,ai)??0,height:Xt(t,4,ai)??0,angle:0}),Be(e,iu,4)?.h().length)for(let s of Be(e,iu,4).h())a.keypoints.push({x:je(s,1,ai,Bt)??0,y:je(s,2,ai,Bt)??0,score:je(s,4,ai,Bt)??0,label:vt(je(s,3,ai))??""});return a}function ga(e){var t=[];for(let r of Li(e,Ax,1))e={x:$t(r,1)??0,y:$t(r,2)??0,z:$t(r,3)??0,visibility:$t(r,4)??0},je(r,5,void 0,Bt)!=null&&(e.presence=$t(r,5)??0),t.push(e);return t}function cn(e){var t=[];for(let r of Li(e,Ix,1))e={x:$t(r,1)??0,y:$t(r,2)??0,z:$t(r,3)??0,visibility:$t(r,4)??0},je(r,5,void 0,Bt)!=null&&(e.presence=$t(r,5)??0),t.push(e);return t}function wf(e){return Array.from(e,t=>t>127?t-256:t)}function vf(e,t){if(e.length!==t.length)throw Error(`Cannot compute cosine similarity between embeddings of different sizes (${e.length} vs. ${t.length}).`);var r=0,i=0,n=0;for(let a=0;a<e.length;a++)r+=e[a]*t[a],i+=e[a]*e[a],n+=t[a]*t[a];if(i<=0||n<=0)throw Error("Cannot compute cosine similarity on embedding with 0 norm.");return r/Math.sqrt(i*n)}function ki(e,t,r){return r=`wasm${r?"_module":""}_internal`,Promise.resolve({wasmLoaderPath:`${t}/${e}_${r}.js`,wasmBinaryPath:`${t}/${e}_${r}.wasm`})}ct[516587230]=[0,nt,bl,$u,Je],ct[518928384]=$u;var Mr=class{};function bf(e){return ge(new ku,1,Fr(e))}Mr.forVisionTasks=function(e,t=!1){return ki("vision",e??Ei``,t)},Mr.forLiteRtLmTextTasks=function(e,t=!1){return ki("litertlm_text",e??Ei``,t)},Mr.forTextTasks=function(e,t=!1){return ki("text",e??Ei``,t)},Mr.forRetrievalTasks=function(e,t=!1){return ki("retrieval",e??Ei``,t)},Mr.forGenAiTasks=function(e,t=!1){return ki("genai",e??Ei``,t)},Mr.forDecisionTasks=function(e,t=!1){return ki("decision",e??Ei``,t)},Mr.forAudioTasks=function(e,t=!1){return ki("audio",e??Ei``,t)};var ku=class extends q{constructor(e){super(e)}},nE=class extends q{constructor(e){super(e)}},$f=[0,J,2,bs,-2,We,Ve,[0,J,We]],aE=class extends q{constructor(e){super(e)}},sE=class extends q{constructor(e){super(e)}};function Tu(e,t){return ge(e,1,Fr(t))}function Su(e,t){return ge(e,2,Fr(t))}var Iu=class extends q{constructor(e){super(e)}},Es=[3,4,5,6,7],oE=class extends q{constructor(e){super(e)}},Q1=class extends q{constructor(e){super(e)}};Q1.prototype.h=fa([0,[0,J,G,-3,J],[0,Es,J,-1,ke,[0,J,G,bs],ke,$f,ke,[0,1,$f],ke,[0,J],ke,[0,J,G,bs]]]);var uE=class{constructor(){this.h=typeof AbortController<"u"}async send(e,t,r){var i=this.h?new AbortController:void 0,n=i&&e.la>0?setTimeout(()=>{i.abort()},e.la):void 0;try{let a=await fetch(e.url,{method:e.bb,headers:{...e.ab},...e.body&&{body:e.body},...e.withCredentials&&{credentials:"include"},signal:e.la&&i?i.signal:null});a.ok?t?.(await a.text()):r?.(a.status)}catch(a){a?.name==="AbortError"?r?.(408):r?.(0)}finally{clearTimeout(n)}}},lE=class extends q{constructor(e){super(e,37)}},xf=[-4,{},wx,J,_x],Ef=[0,G,J,1,G,-1,J,1,J,1,We],kf=[0,J,G,-2],Tf=[0,G,J],Sf=[0,G,J],If=[0,de,-3],Af=[0,J,G,-1,We,ve,-1,G,-5,Ve,[0,G,-4],-1,de,[0,de,-3],J],dE=class extends q{constructor(e){super(e,19)}},cE=ml([-19,{},[0,J,1,[0,G,-6,We,ve,G,-1,We],1,[0,G,1,G,-5],G,-1,[0,J,G,-8],[0,G,-3],[0,G,J,G,-2],[0,G,-1,J,G,-1,J,G,-1,[0,Ve,[0,G,-1],de,G,-5],[0,J,de,ve,-2]],We,[0,G,-3,We,ve,G,-1],[0,J,G,-1],[0,G,-9],[0,G,-6,J,G,1,G,de,J,-1,de,G,-2,J,G,J,G,ve,-1],1,[0,J],1,[0,G,-4],1,Ef,[0,[1,2,3,4,5,6],ke,Ef,ke,Tf,ke,Sf,ke,[0,J],ke,Af,ke,kf],Tf,Sf,Af,[0,[0,J,G,-1,We,ve,-1,G,-4,Ve,[0,G,-4],-1,1,If],[0,J,G,-1,We,ve,-1,G,-4,If]],kf,[0,G,[0,ve,-3,J],J,-2,[0,ve,-1],de],4,[0,G,J,G,-1,We,J,G,-1,J,ve,-1]],J,Ve,[-37,{},Kn,G,Ve,[0,G,-1],ln,1,ln,[0,lt,-1,sf,px,-1],G,[0,ve,G,-1],de,ve,We,G,-1,gx,yx,Kn,ln,J,sf,We,-1,[0,J,-1],G,de,G,Rn,G,-1,af,1,af,xf,de,[0,J,[0,Je,ve,-2],[0,Je]],[0,J,We]],Kn,f1,G,-1,Kn,J,-1,[0,de,-1,J,de],[0,We,-1,G],[0,Kn,de,We],We,1,m1,1,xf]),hE=class{constructor(e){this.i=[],this.o=new uE,this.l=e??"",this.h=setInterval(()=>{this.flush()},6e4)}close(){this.h!==void 0&&(clearInterval(this.h),this.h=void 0),this.flush()}flush(e,t){if(this.error)t?.("net-send-failed");else if(this.i.length===0)e?.();else{var r=this.i;this.i=[],r=(function(i){var n=new dE;return mu(n=ge(n,2,Fr(1786)),3,i)})(r),r=cE(r),this.o.send({url:"https://odml.pa.googleapis.com/v1/log",bb:"POST",la:1e4,body:r,gb:2,ab:{"Content-Type":"application/x-protobuf","x-goog-api-key":this.l},withCredentials:!1},()=>{e?.()},i=>{this.error=Error(`Logging failed with HTTP error: ${i}`),this.i=[],this.h!==void 0&&(clearInterval(this.h),this.h=void 0),t?.("net-send-failed",i)})}}},ks=class{constructor(){this.ba=this.V=this.Y=this.S=this.W=this.U=this.R=0}};function Au(e,t){var r=new Q1;r=se(r,0,1,e.C),r=se(r,0,2,t),t=ge(t=new lE,6,Is(r=r.h(),!1)),(e=e.m).error||e.i.push(t)}function Cf(e,t){var r={R:t.R-e.l.R,U:t.U-e.l.U,W:t.W-e.l.W,S:t.S-e.l.S,Y:t.Y-e.l.Y,V:t.V,ba:t.ba},i=Su(Tu(new Iu,e.D),1);r=J1(e,r),Au(e,i=ir(i,4,Es,r)),e.l=t}function J1(e,t){var r=new nE;return e=es(e=eu(e=ge(r,1,Fr(e.F)),7,t.S),5,t.V),e=es(e,6,t.ba),t.W>0&&es(e,4,t.Y/t.W),t.R!==0&&(r=eu(r=bf(3),2,t.R),ia(e,8,ku,r)),t.U!==0&&(t=eu(r=bf(4),2,t.U),ia(e,8,ku,t)),e}var pE=class{constructor(e,t,r){this.v=performance.now(),this.o=performance.now(),this.i=new Map,this.u=0,this.h=new ks,this.l=new ks,this.m=new hE(r),this.D=(function(i){switch(i){case"AudioClassifier":return 4;case"AudioEmbedder":return 5;case"TextClassifier":return 6;case"TextEmbedder":return 7;case"GestureRecognizer":return 8;case"HandDetector":return 9;case"HandLandmarker":return 10;case"ImageClassifier":return 11;case"ImageEmbedder":return 12;case"ImageSegmenter":return 13;case"ObjectDetector":return 14;case"FaceDetector":return 15;case"FaceLandmarker":return 16;case"InteractiveSegmenter":case"InteractiveSegmenterLegacy":return 18;case"HolisticLandmarker":return 20;case"LlmInference":return 21;case"LanguageDetector":return 22;case"PoseLandmarker":return 23;case"UniversalEmbedder":return 28;case"SemanticRetriever":return 29;case"DecisionMaker":return 30;case"TextSummarizer":return 26;case"TextProofreader":return 27;case"AudioTranscriber":return 31;case"TextToSpeech":return 32;default:return 0}})(e),this.F=(function(i){switch(i){case"IMAGE":return 11;case"VIDEO":return 12;case"LIVE_STREAM":return 13;case"AUDIO_CLIPS":return 14;case"AUDIO_STREAM":return 15;default:return 10}})(t),e=new oE,typeof navigator>"u"?t=0:(t=navigator.userAgent,t=/Android/i.test(t)?1:/iPhone|iPad|iPod/i.test(t)?2:/Windows/i.test(t)?5:/Macintosh/i.test(t)?4:/Linux/i.test(t)?3:0),e=ge(e,1,Fr(t)),e=ge(e,2,Pr("")),e=ge(e,3,Pr("")),e=ge(e,4,Pr("1.2.3")),e=ge(e,5,Pr("")),this.C=ge(e,6,Fr((function(){var i=globalThis.__HOST_ENVIRONMENT__;if(typeof i=="string")switch(i){case"ANDROID":return 1;case"IOS":return 2;case"PYTHON":return 3;case"WEB":break;case"FLUTTER":return 5;case"FLUTTER_WEB":return 6;default:return 0}return 4})()))}ya(){var e=new sE;e=es(e=ge(e,1,Fr(this.F)),3,performance.now()-this.v),Au(this,e=ir(Su(Tu(new Iu,this.D),0),3,Es,e)),this.o=performance.now()}za(e){var t=this.i.get(e);if(t!==void 0&&(this.i.delete(e),e=performance.now()-t,++this.h.W,this.h.Y+=e,this.h.V=Math.max(this.h.V,e),this.u=Math.max(this.u,e),performance.now()>this.o+3e4)){for(let[r,i]of this.i.entries())e=r,i<t&&(this.h.S++,this.i.delete(e));t={...this.h,ba:performance.now()-this.o},this.h.V=0,this.o=performance.now(),Cf(this,t)}}xa(){var e={...this.h,S:this.h.S+this.i.size,V:this.u,ba:performance.now()-this.v};Cf(this,e);var t=new aE;t=se(t,0,2,e=J1(this,e)),Au(this,t=ir(e=Su(Tu(new Iu,this.D),2),5,Es,t))}close(){var e=this.m;typeof e.close=="function"?e.close():e.flush()}};function El(){var e=navigator;return typeof OffscreenCanvas<"u"&&(!(function(t=navigator){return(t=t.userAgent).includes("Safari")&&!t.includes("Chrome")})(e)||!!((e=e.userAgent.match(/Version\/([\d]+).*Safari/))&&e.length>=1&&Number(e[1])>=17))}async function Of(e){if(typeof importScripts!="function"){let t=document.createElement("script");return t.src=e.toString(),t.crossOrigin="anonymous",new Promise((r,i)=>{t.addEventListener("load",()=>{r()},!1),t.addEventListener("error",n=>{i(n)},!1),document.body.appendChild(t)})}try{importScripts(e.toString())}catch(t){if(!(t instanceof TypeError))throw t;{let r=self.import;r?await r(e.toString()):await import(e.toString())}}}function kl(e){return e.videoWidth!==void 0?[e.videoWidth,e.videoHeight]:e.naturalWidth!==void 0?[e.naturalWidth,e.naturalHeight]:e.displayWidth!==void 0?[e.displayWidth,e.displayHeight]:[e.width,e.height]}function ae(e,t,r){e.o||console.error("No wasm multistream support detected: ensure dependency inclusion of :gl_graph_runner_internal_multi_input target"),r(t=e.j.stringToNewUTF8(t)),e.j._free(t)}function e0(e,t,r){if(!e.j.canvas)throw Error("No OpenGL canvas configured.");if(r?e.j._bindTextureToStream(r):e.j._bindTextureToCanvas(),!(r=e.j.canvas.getContext("webgl2")||e.j.canvas.getContext("webgl")))throw Error("Failed to obtain WebGL context from the provided canvas. `getContext()` should only be invoked with `webgl` or `webgl2`.");e.j.gpuOriginForWebTexturesIsBottomLeft&&r.pixelStorei(r.UNPACK_FLIP_Y_WEBGL,!0),r.texImage2D(r.TEXTURE_2D,0,r.RGBA,r.RGBA,r.UNSIGNED_BYTE,t),e.j.gpuOriginForWebTexturesIsBottomLeft&&r.pixelStorei(r.UNPACK_FLIP_Y_WEBGL,!1);var[i,n]=kl(t);return!e.l||i===e.j.canvas.width&&n===e.j.canvas.height||(e.j.canvas.width=i,e.j.canvas.height=n),[i,n]}function Rf(e,t,r){e.o||console.error("No wasm multistream support detected: ensure dependency inclusion of :gl_graph_runner_internal_multi_input target");var i=new Uint32Array(t.length);for(let n=0;n<t.length;n++)i[n]=e.j.stringToNewUTF8(t[n]);t=e.j._malloc(4*i.length),e.j.HEAPU32.set(i,t>>2),r(t);for(let n of i)e.j._free(n);e.j._free(t)}function br(e,t,r){e.j.simpleListeners=e.j.simpleListeners||{},e.j.simpleListeners[t]=r}function si(e,t,r){var i=[];e.j.simpleListeners=e.j.simpleListeners||{},e.j.simpleListeners[t]=(n,a,s)=>{a?(r(i,s),i=[]):i.push(n)}}var t0=class{constructor(e,t){this.l=!0,this.j=e,this.h=null,this.i=0,this.o=typeof this.j._addIntToInputStream=="function",t!==void 0?this.j.canvas=t:El()?this.j.canvas=new OffscreenCanvas(1,1):(console.warn("OffscreenCanvas not supported and GraphRunner constructor glCanvas parameter is undefined. Creating backup canvas."),this.j.canvas=document.createElement("canvas"))}async initializeGraph(e){var t=await(await fetch(e)).arrayBuffer();e=!(e.endsWith(".pbtxt")||e.endsWith(".textproto")),this.setGraph(new Uint8Array(t),e)}setGraphFromString(e){this.setGraph(new TextEncoder().encode(e),!1)}setGraph(e,t){var r=e.length,i=this.j._malloc(r);this.j.HEAPU8.set(e,i),t?this.j._changeBinaryGraph(r,i):this.j._changeTextGraph(r,i),this.j._free(i)}configureAudio(e,t,r,i,n){this.j._configureAudio||console.warn('Attempting to use configureAudio without support for input audio. Is build dep ":gl_graph_runner_audio" missing?'),ae(this,i||"input_audio",a=>{ae(this,n=n||"audio_header",s=>{this.j._configureAudio(a,s,e,t??0,r)})})}setAutoResizeCanvas(e){this.l=e}setAutoRenderToScreen(e){this.j._setAutoRenderToScreen(e)}setGpuBufferVerticalFlip(e){this.j.gpuOriginForWebTexturesIsBottomLeft=e}ka(e){br(this,"__graph_config__",t=>{e(t)}),ae(this,"__graph_config__",t=>{this.j._getGraphConfig(t,void 0)}),delete this.j.simpleListeners.__graph_config__}attachErrorListener(e){this.j.errorListener=e}attachEmptyPacketListener(e,t){this.j.emptyPacketListeners=this.j.emptyPacketListeners||{},this.j.emptyPacketListeners[e]=t}addAudioToStream(e,t,r){this.addAudioToStreamWithShape(e,0,0,t,r)}addAudioToStreamWithShape(e,t,r,i,n){var a=4*e.length;this.i!==a&&(this.h&&this.j._free(this.h),this.h=this.j._malloc(a),this.i=a),this.j.HEAPF32.set(e,this.h/4),ae(this,i,s=>{this.j._addAudioToInputStream(this.h,t,r,s,n)})}addGpuBufferToStream(e,t,r){ae(this,t,i=>{var[n,a]=e0(this,e,i);this.j._addBoundTextureToStream(i,n,a,r)})}addBoolToStream(e,t,r){ae(this,t,i=>{this.j._addBoolToInputStream(e,i,r)})}addDoubleToStream(e,t,r){ae(this,t,i=>{this.j._addDoubleToInputStream(e,i,r)})}addFloatToStream(e,t,r){ae(this,t,i=>{this.j._addFloatToInputStream(e,i,r)})}addIntToStream(e,t,r){ae(this,t,i=>{this.j._addIntToInputStream(e,i,r)})}addUintToStream(e,t,r){ae(this,t,i=>{this.j._addUintToInputStream(e,i,r)})}addStringToStream(e,t,r){ae(this,t,i=>{ae(this,e,n=>{this.j._addStringToInputStream(n,i,r)})})}addStringRecordToStream(e,t,r){ae(this,t,i=>{Rf(this,Object.keys(e),n=>{Rf(this,Object.values(e),a=>{this.j._addFlatHashMapToInputStream(n,a,Object.keys(e).length,i,r)})})})}addProtoToStream(e,t,r,i){ae(this,r,n=>{ae(this,t,a=>{var s=this.j._malloc(e.length);this.j.HEAPU8.set(e,s),this.j._addProtoToInputStream(s,e.length,a,n,i),this.j._free(s)})})}addEmptyPacketToStream(e,t){ae(this,e,r=>{this.j._addEmptyPacketToInputStream(r,t)})}addBoolVectorToStream(e,t,r){ae(this,t,i=>{var n=this.j._allocateBoolVector(e.length);if(!n)throw Error("Unable to allocate new bool vector on heap.");for(let a of e)this.j._addBoolVectorEntry(n,a);this.j._addBoolVectorToInputStream(n,i,r)})}addDoubleVectorToStream(e,t,r){ae(this,t,i=>{var n=this.j._allocateDoubleVector(e.length);if(!n)throw Error("Unable to allocate new double vector on heap.");for(let a of e)this.j._addDoubleVectorEntry(n,a);this.j._addDoubleVectorToInputStream(n,i,r)})}addFloatVectorToStream(e,t,r){ae(this,t,i=>{var n=this.j._allocateFloatVector(e.length);if(!n)throw Error("Unable to allocate new float vector on heap.");for(let a of e)this.j._addFloatVectorEntry(n,a);this.j._addFloatVectorToInputStream(n,i,r)})}addIntVectorToStream(e,t,r){ae(this,t,i=>{var n=this.j._allocateIntVector(e.length);if(!n)throw Error("Unable to allocate new int vector on heap.");for(let a of e)this.j._addIntVectorEntry(n,a);this.j._addIntVectorToInputStream(n,i,r)})}addUintVectorToStream(e,t,r){ae(this,t,i=>{var n=this.j._allocateUintVector(e.length);if(!n)throw Error("Unable to allocate new unsigned int vector on heap.");for(let a of e)this.j._addUintVectorEntry(n,a);this.j._addUintVectorToInputStream(n,i,r)})}addStringVectorToStream(e,t,r){ae(this,t,i=>{var n=this.j._allocateStringVector(e.length);if(!n)throw Error("Unable to allocate new string vector on heap.");for(let a of e)ae(this,a,s=>{this.j._addStringVectorEntry(n,s)});this.j._addStringVectorToInputStream(n,i,r)})}addBoolToInputSidePacket(e,t){ae(this,t,r=>{this.j._addBoolToInputSidePacket(e,r)})}addDoubleToInputSidePacket(e,t){ae(this,t,r=>{this.j._addDoubleToInputSidePacket(e,r)})}addFloatToInputSidePacket(e,t){ae(this,t,r=>{this.j._addFloatToInputSidePacket(e,r)})}addIntToInputSidePacket(e,t){ae(this,t,r=>{this.j._addIntToInputSidePacket(e,r)})}addUintToInputSidePacket(e,t){ae(this,t,r=>{this.j._addUintToInputSidePacket(e,r)})}addStringToInputSidePacket(e,t){ae(this,t,r=>{ae(this,e,i=>{this.j._addStringToInputSidePacket(i,r)})})}addProtoToInputSidePacket(e,t,r){ae(this,r,i=>{ae(this,t,n=>{var a=this.j._malloc(e.length);this.j.HEAPU8.set(e,a),this.j._addProtoToInputSidePacket(a,e.length,n,i),this.j._free(a)})})}addBoolVectorToInputSidePacket(e,t){ae(this,t,r=>{var i=this.j._allocateBoolVector(e.length);if(!i)throw Error("Unable to allocate new bool vector on heap.");for(let n of e)this.j._addBoolVectorEntry(i,n);this.j._addBoolVectorToInputSidePacket(i,r)})}addDoubleVectorToInputSidePacket(e,t){ae(this,t,r=>{var i=this.j._allocateDoubleVector(e.length);if(!i)throw Error("Unable to allocate new double vector on heap.");for(let n of e)this.j._addDoubleVectorEntry(i,n);this.j._addDoubleVectorToInputSidePacket(i,r)})}addFloatVectorToInputSidePacket(e,t){ae(this,t,r=>{var i=this.j._allocateFloatVector(e.length);if(!i)throw Error("Unable to allocate new float vector on heap.");for(let n of e)this.j._addFloatVectorEntry(i,n);this.j._addFloatVectorToInputSidePacket(i,r)})}addIntVectorToInputSidePacket(e,t){ae(this,t,r=>{var i=this.j._allocateIntVector(e.length);if(!i)throw Error("Unable to allocate new int vector on heap.");for(let n of e)this.j._addIntVectorEntry(i,n);this.j._addIntVectorToInputSidePacket(i,r)})}addUintVectorToInputSidePacket(e,t){ae(this,t,r=>{var i=this.j._allocateUintVector(e.length);if(!i)throw Error("Unable to allocate new unsigned int vector on heap.");for(let n of e)this.j._addUintVectorEntry(i,n);this.j._addUintVectorToInputSidePacket(i,r)})}addStringVectorToInputSidePacket(e,t){ae(this,t,r=>{var i=this.j._allocateStringVector(e.length);if(!i)throw Error("Unable to allocate new string vector on heap.");for(let n of e)ae(this,n,a=>{this.j._addStringVectorEntry(i,a)});this.j._addStringVectorToInputSidePacket(i,r)})}attachBoolListener(e,t){br(this,e,t),ae(this,e,r=>{this.j._attachBoolListener(r)})}attachBoolVectorListener(e,t){si(this,e,t),ae(this,e,r=>{this.j._attachBoolVectorListener(r)})}attachIntListener(e,t){br(this,e,t),ae(this,e,r=>{this.j._attachIntListener(r)})}attachIntVectorListener(e,t){si(this,e,t),ae(this,e,r=>{this.j._attachIntVectorListener(r)})}attachUintListener(e,t){br(this,e,t),ae(this,e,r=>{this.j._attachUintListener(r)})}attachUintVectorListener(e,t){si(this,e,t),ae(this,e,r=>{this.j._attachUintVectorListener(r)})}attachDoubleListener(e,t){br(this,e,t),ae(this,e,r=>{this.j._attachDoubleListener(r)})}attachDoubleVectorListener(e,t){si(this,e,t),ae(this,e,r=>{this.j._attachDoubleVectorListener(r)})}attachFloatListener(e,t){br(this,e,t),ae(this,e,r=>{this.j._attachFloatListener(r)})}attachFloatVectorListener(e,t){si(this,e,t),ae(this,e,r=>{this.j._attachFloatVectorListener(r)})}attachStringListener(e,t){br(this,e,t),ae(this,e,r=>{this.j._attachStringListener(r)})}attachStringVectorListener(e,t){si(this,e,t),ae(this,e,r=>{this.j._attachStringVectorListener(r)})}attachProtoListener(e,t,r){br(this,e,t),ae(this,e,i=>{this.j._attachProtoListener(i,r||!1)})}attachProtoVectorListener(e,t,r){si(this,e,t),ae(this,e,i=>{this.j._attachProtoVectorListener(i,r||!1)})}attachAudioListener(e,t,r){this.j._attachAudioListener||console.warn('Attempting to use attachAudioListener without support for output audio. Is build dep ":gl_graph_runner_audio_out" missing?'),br(this,e,(i,n)=>{i=new Float32Array(i.buffer,i.byteOffset,i.length/4),t(i,n)}),ae(this,e,i=>{this.j._attachAudioListener(i,r||!1)})}finishProcessing(){this.j._waitUntilIdle()}closeGraph(){this.j._closeGraph(),this.j.simpleListeners=void 0,this.j.emptyPacketListeners=void 0}};function r0(e){return class extends e{get pa(){return this.j}Sa(){if(typeof this.pa._mediapipeLoggerGetEncodedApiKey=="function"){let t=this.pa._mediapipeLoggerGetEncodedApiKey();return this.pa._decodeBase64(t)}}}}function i0(e){return class extends e{Za(){this.j._registerModelResourcesGraphService()}}}var fE=r0(i0(t0)),mE=class extends fE{};async function gE(e,t,r,i){return e=await(async(n,a,s,o,u)=>{if(a&&await Of(a),!self.ModuleFactory||s&&(await Of(s),!self.ModuleFactory))throw Error("ModuleFactory not set.");return self.Module&&u&&((a=self.Module).locateFile=u.locateFile,u.mainScriptUrlOrBlob&&(a.mainScriptUrlOrBlob=u.mainScriptUrlOrBlob)),u=await self.ModuleFactory(self.Module||u),self.ModuleFactory=self.Module=void 0,new n(u,o)})(e,r.wasmLoaderPath,r.assetLoaderPath,t,{locateFile:n=>n.endsWith(".wasm")?r.wasmBinaryPath.toString():r.assetBinaryPath&&n.endsWith(".data")?r.assetBinaryPath.toString():n}),(function(n,a){a=a.runningMode??"";var s=n.h.Sa();n.o=new pE(n.D(),a,s)})(e,i),await e.A(i),e}async function as(e,t,r,i){return gE(e,t,r,i)}function au(e,t,r){try{e.h.j.FS_unlink(`/${r}`)}catch{}e.h.j.FS_createDataFile("/",r,t,!0,!1,!0),Cu(e,`/${r}`)}function Cu(e,t){var r=Be(e.baseOptions,xs,1)||new xs;typeof t=="string"?(ge(r,2,Pr(t)),ge(r,1)):t instanceof Uint8Array&&(ge(r,1,Is(t,!1)),ge(r,2)),se(e.baseOptions,0,1,r)}function zf(e){try{let t=e.L.length;if(t===1)throw Error(e.L[0].message);if(t>1)throw Error("Encountered multiple errors: "+e.L.map(r=>r.message).join(", "))}finally{e.L=[]}}function Q(e,t){e.J=Math.max(e.J,t)}function js(e,t){e.F=new Rt,Nt(e.F,2,"PassThroughCalculator"),He(e.F,"free_memory"),Ie(e.F,"free_memory_unused_out"),Ze(t,"free_memory"),Zt(t,e.F)}function vn(e,t){He(e.F,t),Ie(e.F,t+"_unused_out")}function Hs(e){e.h.addBoolToStream(!0,"free_memory",e.J)}var Ts=class{constructor(e){this.h=e,this.L=[],this.J=0,this.h.setAutoRenderToScreen(!1)}l(e,t=!0,r=!1,i=!1){if(t){let n=e.baseOptions||{};if(e.baseOptions?.modelAssetBuffer&&e.baseOptions?.modelAssetPath)throw Error("Cannot set both baseOptions.modelAssetPath and baseOptions.modelAssetBuffer");if(!(Be(this.baseOptions,xs,1)?.h()||Be(this.baseOptions,xs,1)?.l()||e.baseOptions?.modelAssetBuffer||e.baseOptions?.modelAssetPath))throw Error("Either baseOptions.modelAssetPath or baseOptions.modelAssetBuffer must be set");(function(s,o,u=!1){var d=Be(s.baseOptions,$s,3);if(!d){var h=d=new $s,p=new cf;ir(h,4,Ur,p)}"delegate"in o&&(o.delegate==="GPU"?(o=d,h=new _1,ir(o,2,Ur,h)):(o=d,h=new cf,ir(o,4,Ur,h))),u&&(u=d.l(),o=d.h()||u?.h()===!0,u=new v1,o?se(u,0,9,o=new $x):se(u,0,8,o=new bx),ir(d,6,Ur,u)),se(s.baseOptions,0,3,d)})(this,n,i);let a=r?"model.litertlm":"model.dat";if(n.modelAssetPath)return fetch(n.modelAssetPath.toString()).then(s=>{if(s.ok)return s.arrayBuffer();throw Error(`Failed to fetch model: ${n.modelAssetPath} (${s.status})`)}).then(s=>{au(this,new Uint8Array(s),a),this.u(),this.M()});if(n.modelAssetBuffer instanceof Uint8Array)r?au(this,n.modelAssetBuffer,a):Cu(this,n.modelAssetBuffer);else if(n.modelAssetBuffer)return(async function(s){for(var o=[],u=0;;){let{done:d,value:h}=await s.read();if(d)break;o.push(h),u+=h.length}if(o.length===0)return new Uint8Array(0);if(o.length===1)return o[0];s=new Uint8Array(u),u=0;for(let d of o)s.set(d,u),u+=d.length;return s})(n.modelAssetBuffer).then(s=>{r?au(this,s,a):Cu(this,s),this.u(),this.M()})}return this.u(),this.M(),Promise.resolve()}M(){}ka(){var e;if(this.h.ka(t=>{e=Ex(t)}),!e)throw Error("Failed to retrieve CalculatorGraphConfig");return e}setGraph(e,t){this.h.attachErrorListener((r,i)=>{this.L.push(Error(i))}),this.h.Za(),this.h.setGraph(e,t),this.o?.ya(),this.F=void 0,zf(this)}finishProcessing(e){this.h.finishProcessing(),zf(this),this.o&&e!==void 0&&this.o.za(e)}close(){this.F=void 0,this.o?.xa(),this.o?.close(),this.h.closeGraph()}};function Et(e,t){if(!e)throw Error(`Unable to obtain required WebGL resource: ${t}`);return e}Ts.prototype.close=Ts.prototype.close;var Ou=class{constructor(t,r,i,n){this.h=t,this.i=r,this.o=i,this.l=n}bind(){this.h.bindVertexArray(this.i)}close(){this.h.deleteVertexArray(this.i),this.h.deleteBuffer(this.o),this.h.deleteBuffer(this.l)}};function Bf(e,t,r){var i=e.h;if(r=Et(i.createShader(r),"Failed to create WebGL shader"),i.shaderSource(r,t),i.compileShader(r),!i.getShaderParameter(r,i.COMPILE_STATUS))throw Error(`Could not compile WebGL shader: ${i.getShaderInfoLog(r)}`);return i.attachShader(e.i,r),r}function Nf(e,t){var r=e.h,i=Et(r.createVertexArray(),"Failed to create vertex array");r.bindVertexArray(i);var n=Et(r.createBuffer(),"Failed to create buffer");r.bindBuffer(r.ARRAY_BUFFER,n),r.enableVertexAttribArray(e.G),r.vertexAttribPointer(e.G,2,r.FLOAT,!1,0,0),r.bufferData(r.ARRAY_BUFFER,new Float32Array([-1,-1,-1,1,1,1,1,-1]),r.STATIC_DRAW);var a=Et(r.createBuffer(),"Failed to create buffer");return r.bindBuffer(r.ARRAY_BUFFER,a),r.enableVertexAttribArray(e.L),r.vertexAttribPointer(e.L,2,r.FLOAT,!1,0,0),r.bufferData(r.ARRAY_BUFFER,new Float32Array(t?[0,1,0,0,1,0,1,1]:[0,0,0,1,1,1,1,0]),r.STATIC_DRAW),r.bindBuffer(r.ARRAY_BUFFER,null),r.bindVertexArray(null),new Ou(r,i,n,a)}function Tl(e,t){if(e.h){if(t!==e.h)throw Error("Cannot change GL context once initialized")}else e.h=t}function ya(e,t,r,i){return Tl(e,t),e.i||(e.o(),e.J()),r?(e.m||(e.m=Nf(e,!0)),r=e.m):(e.F||(e.F=Nf(e,!1)),r=e.F),t.useProgram(e.i),r.bind(),e.l(),e=i(),r.h.bindVertexArray(null),e}function li(e,t,r){return Tl(e,t),e=Et(t.createTexture(),"Failed to create texture"),t.bindTexture(t.TEXTURE_2D,e),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_S,t.CLAMP_TO_EDGE),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_T,t.CLAMP_TO_EDGE),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_MIN_FILTER,r??t.LINEAR),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_MAG_FILTER,r??t.LINEAR),t.bindTexture(t.TEXTURE_2D,null),e}function Ks(e,t,r){Tl(e,t),e.D||(e.D=Et(t.createFramebuffer(),"Failed to create framebuffe.")),t.bindFramebuffer(t.FRAMEBUFFER,e.D),t.framebufferTexture2D(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,r,0)}function Sl(e){e.h?.bindFramebuffer(e.h.FRAMEBUFFER,null)}var Ui=class{C(){return`
  precision mediump float;
  varying vec2 vTex;
  uniform sampler2D inputTexture;
  void main() {
    gl_FragColor = texture2D(inputTexture, vTex);
  }
 `}o(){var e=this.h;if(this.i=Et(e.createProgram(),"Failed to create WebGL program"),this.ea=Bf(this,`
  attribute vec2 aVertex;
  attribute vec2 aTex;
  varying vec2 vTex;
  void main(void) {
    gl_Position = vec4(aVertex, 0.0, 1.0);
    vTex = aTex;
  }`,e.VERTEX_SHADER),this.aa=Bf(this,this.C(),e.FRAGMENT_SHADER),e.linkProgram(this.i),!e.getProgramParameter(this.i,e.LINK_STATUS))throw Error(`Error during program linking: ${e.getProgramInfoLog(this.i)}`);this.G=e.getAttribLocation(this.i,"aVertex"),this.L=e.getAttribLocation(this.i,"aTex")}J(){}l(){}close(){if(this.i){let e=this.h;e.deleteProgram(this.i),e.deleteShader(this.ea),e.deleteShader(this.aa)}this.D&&this.h.deleteFramebuffer(this.D),this.F&&this.F.close(),this.m&&this.m.close()}},yE=class extends Ui{C(){return`
  precision mediump float;
  uniform sampler2D backgroundTexture;
  uniform sampler2D maskTexture;
  uniform sampler2D colorMappingTexture;
  varying vec2 vTex;
  void main() {
    vec4 backgroundColor = texture2D(backgroundTexture, vTex);
    float category = texture2D(maskTexture, vTex).r;
    vec4 categoryColor = texture2D(colorMappingTexture, vec2(category, 0.0));
    gl_FragColor = mix(backgroundColor, categoryColor, categoryColor.a);
  }
 `}J(){var e=this.h;e.activeTexture(e.TEXTURE1),this.v=li(this,e,e.LINEAR),e.activeTexture(e.TEXTURE2),this.u=li(this,e,e.NEAREST)}o(){super.o();var e=this.h;this.P=Et(e.getUniformLocation(this.i,"backgroundTexture"),"Uniform location"),this.Z=Et(e.getUniformLocation(this.i,"colorMappingTexture"),"Uniform location"),this.M=Et(e.getUniformLocation(this.i,"maskTexture"),"Uniform location")}l(){super.l();var e=this.h;e.uniform1i(this.M,0),e.uniform1i(this.P,1),e.uniform1i(this.Z,2)}close(){this.v&&this.h.deleteTexture(this.v),this.u&&this.h.deleteTexture(this.u),super.close()}},_E=class extends Ui{C(){return`
  precision mediump float;
  uniform sampler2D maskTexture;
  uniform sampler2D defaultTexture;
  uniform sampler2D overlayTexture;
  varying vec2 vTex;
  void main() {
    float confidence = texture2D(maskTexture, vTex).r;
    vec4 defaultColor = texture2D(defaultTexture, vTex);
    vec4 overlayColor = texture2D(overlayTexture, vTex);
    // Apply the alpha from the overlay and merge in the default color
    overlayColor = mix(defaultColor, overlayColor, overlayColor.a);
    gl_FragColor = mix(defaultColor, overlayColor, confidence);
  }
 `}J(){var e=this.h;e.activeTexture(e.TEXTURE1),this.u=li(this,e),e.activeTexture(e.TEXTURE2),this.v=li(this,e)}o(){super.o();var e=this.h;this.M=Et(e.getUniformLocation(this.i,"defaultTexture"),"Uniform location"),this.P=Et(e.getUniformLocation(this.i,"overlayTexture"),"Uniform location"),this.K=Et(e.getUniformLocation(this.i,"maskTexture"),"Uniform location")}l(){super.l();var e=this.h;e.uniform1i(this.K,0),e.uniform1i(this.M,1),e.uniform1i(this.P,2)}close(){this.u&&this.h.deleteTexture(this.u),this.v&&this.h.deleteTexture(this.v),super.close()}};function Lr(e,t){switch(t){case 0:return e.h.find(r=>r instanceof Uint8Array);case 1:return e.h.find(r=>r instanceof Float32Array);case 2:return e.h.find(r=>typeof WebGLTexture<"u"&&r instanceof WebGLTexture);default:throw Error(`Type is not supported: ${t}`)}}function Ru(e){var t=Lr(e,1);if(!t){if(t=Lr(e,0))t=new Float32Array(t).map(i=>i/255);else{t=new Float32Array(e.width*e.height);let i=bn(e);var r=Il(e);if(Ks(r,i,n0(e)),"iPad Simulator;iPhone Simulator;iPod Simulator;iPad;iPhone;iPod".split(";").includes(navigator.platform)||navigator.userAgent.includes("Mac")&&"document"in self&&"ontouchend"in self.document){r=new Float32Array(e.width*e.height*4),i.readPixels(0,0,e.width,e.height,i.RGBA,i.FLOAT,r);for(let n=0,a=0;n<t.length;++n,a+=4)t[n]=r[a]}else i.readPixels(0,0,e.width,e.height,i.RED,i.FLOAT,t)}e.h.push(t)}return t}function n0(e){var t=Lr(e,2);if(!t){let r=bn(e);t=s0(e);let i=Ru(e),n=a0(e);r.texImage2D(r.TEXTURE_2D,0,n,e.width,e.height,0,r.RED,r.FLOAT,i),zu(e)}return t}function bn(e){if(!e.canvas)throw Error("Conversion to different image formats require that a canvas is passed when initializing the image.");return e.i||(e.i=Et(e.canvas.getContext("webgl2"),"You cannot use a canvas that is already bound to a different type of rendering context.")),e.i}function a0(e){if(e=bn(e),!Qa)if(e.getExtension("EXT_color_buffer_float")&&e.getExtension("OES_texture_float_linear")&&e.getExtension("EXT_float_blend"))Qa=e.R32F;else{if(!e.getExtension("EXT_color_buffer_half_float"))throw Error("GPU does not fully support 4-channel float32 or float16 formats");Qa=e.R16F}return Qa}function Il(e){return e.l||(e.l=new Ui),e.l}function s0(e){var t=bn(e);t.viewport(0,0,e.width,e.height),t.activeTexture(t.TEXTURE0);var r=Lr(e,2);return r||(r=li(Il(e),t,e.o?t.LINEAR:t.NEAREST),e.h.push(r),e.u=!0),t.bindTexture(t.TEXTURE_2D,r),r}function zu(e){e.i.bindTexture(e.i.TEXTURE_2D,null)}var Qa,st=class{constructor(e,t,r,i,n,a,s){this.h=e,this.o=t,this.u=r,this.canvas=i,this.l=n,this.width=a,this.height=s,this.u&&--Mf===0&&console.error("You seem to be creating MPMask instances without invoking .close(). This leaks resources.")}Ua(){return!!Lr(this,0)}ua(){return!!Lr(this,1)}X(){return!!Lr(this,2)}ta(){return(t=Lr(e=this,0))||(t=Ru(e),t=new Uint8Array(t.map(r=>Math.round(255*r))),e.h.push(t)),t;var e,t}sa(){return Ru(this)}T(){return n0(this)}clone(){var e=[];for(let t of this.h){let r;if(t instanceof Uint8Array)r=new Uint8Array(t);else if(t instanceof Float32Array)r=new Float32Array(t);else{if(!(t instanceof WebGLTexture))throw Error(`Type is not supported: ${t}`);{let i=bn(this),n=Il(this);i.activeTexture(i.TEXTURE1),r=li(n,i,this.o?i.LINEAR:i.NEAREST),i.bindTexture(i.TEXTURE_2D,r);let a=a0(this);i.texImage2D(i.TEXTURE_2D,0,a,this.width,this.height,0,i.RED,i.FLOAT,null),i.bindTexture(i.TEXTURE_2D,null),Ks(n,i,r),ya(n,i,!1,()=>{s0(this),i.clearColor(0,0,0,0),i.clear(i.COLOR_BUFFER_BIT),i.drawArrays(i.TRIANGLE_FAN,0,4),zu(this)}),Sl(n),zu(this)}}e.push(r)}return new st(e,this.o,this.X(),this.canvas,this.l,this.width,this.height)}close(){this.u&&bn(this).deleteTexture(Lr(this,2)),Mf=-1}};st.prototype.close=st.prototype.close,st.prototype.clone=st.prototype.clone,st.prototype.getAsWebGLTexture=st.prototype.T,st.prototype.getAsFloat32Array=st.prototype.sa,st.prototype.getAsUint8Array=st.prototype.ta,st.prototype.hasWebGLTexture=st.prototype.X,st.prototype.hasFloat32Array=st.prototype.ua,st.prototype.hasUint8Array=st.prototype.Ua;var Mf=250,wE={color:"white",lineWidth:4,radius:6};function su(e){return{...wE,fillColor:(e=e||{}).color,...e}}function Nr(e,t){return e instanceof Function?e(t):e}function Df(e,t,r){return Math.max(Math.min(t,r),Math.min(Math.max(t,r),e))}function Xn(e){if(!e.l)throw Error("CPU rendering requested but CanvasRenderingContext2D not provided.");return e.l}function aa(e){if(!e.u)throw Error("GPU rendering requested but WebGL2RenderingContext not provided.");return e.u}function Lf(e,t,r){if(t.X())r(t.T());else{let i=t.ua()?t.sa():t.ta();e.o=e.o??new Ui;let n=aa(e);r((e=new st([i],t.o,!1,n.canvas,e.o,t.width,t.height)).T()),e.close()}}function Pf(e,t,r,i){var n=(function(o){return o.h||(o.h=new yE),o.h})(e),a=aa(e),s=Array.isArray(r)?new ImageData(new Uint8ClampedArray(r),1,1):r;ya(n,a,!0,()=>{(function(u,d,h,p){var f=u.h;if(f.activeTexture(f.TEXTURE0),f.bindTexture(f.TEXTURE_2D,d),f.activeTexture(f.TEXTURE1),f.bindTexture(f.TEXTURE_2D,u.v),f.texImage2D(f.TEXTURE_2D,0,f.RGBA,f.RGBA,f.UNSIGNED_BYTE,h),u.K&&(function(g,y){if(g!==y)return!1;g=g.entries(),y=y.entries();for(let[b,E]of g){g=b;let v=E,w=y.next();if(w.done)return!1;let[k,T]=w.value;if(g!==k||v[0]!==T[0]||v[1]!==T[1]||v[2]!==T[2]||v[3]!==T[3])return!1}return!!y.next().done})(u.K,p))f.activeTexture(f.TEXTURE2),f.bindTexture(f.TEXTURE_2D,u.u);else{u.K=p;let g=Array(1024).fill(0);p.forEach((y,b)=>{if(y.length!==4)throw Error(`Color at index ${b} is not a four-channel value.`);g[4*b]=y[0],g[4*b+1]=y[1],g[4*b+2]=y[2],g[4*b+3]=y[3]}),f.activeTexture(f.TEXTURE2),f.bindTexture(f.TEXTURE_2D,u.u),f.texImage2D(f.TEXTURE_2D,0,f.RGBA,256,1,0,f.RGBA,f.UNSIGNED_BYTE,new Uint8Array(g))}})(n,t,s,i),a.clearColor(0,0,0,0),a.clear(a.COLOR_BUFFER_BIT),a.drawArrays(a.TRIANGLE_FAN,0,4);var o=n.h;o.activeTexture(o.TEXTURE0),o.bindTexture(o.TEXTURE_2D,null),o.activeTexture(o.TEXTURE1),o.bindTexture(o.TEXTURE_2D,null),o.activeTexture(o.TEXTURE2),o.bindTexture(o.TEXTURE_2D,null)})}function Uf(e,t,r,i){var n=aa(e),a=(function(u){return u.i||(u.i=new _E),u.i})(e),s=Array.isArray(r)?new ImageData(new Uint8ClampedArray(r),1,1):r,o=Array.isArray(i)?new ImageData(new Uint8ClampedArray(i),1,1):i;ya(a,n,!0,()=>{var u=a.h;u.activeTexture(u.TEXTURE0),u.bindTexture(u.TEXTURE_2D,t),u.activeTexture(u.TEXTURE1),u.bindTexture(u.TEXTURE_2D,a.u),u.texImage2D(u.TEXTURE_2D,0,u.RGBA,u.RGBA,u.UNSIGNED_BYTE,s),u.activeTexture(u.TEXTURE2),u.bindTexture(u.TEXTURE_2D,a.v),u.texImage2D(u.TEXTURE_2D,0,u.RGBA,u.RGBA,u.UNSIGNED_BYTE,o),n.clearColor(0,0,0,0),n.clear(n.COLOR_BUFFER_BIT),n.drawArrays(n.TRIANGLE_FAN,0,4),n.bindTexture(n.TEXTURE_2D,null),(u=a.h).activeTexture(u.TEXTURE0),u.bindTexture(u.TEXTURE_2D,null),u.activeTexture(u.TEXTURE1),u.bindTexture(u.TEXTURE_2D,null),u.activeTexture(u.TEXTURE2),u.bindTexture(u.TEXTURE_2D,null)})}var St=class{constructor(e,t){typeof CanvasRenderingContext2D<"u"&&e instanceof CanvasRenderingContext2D||e instanceof OffscreenCanvasRenderingContext2D?(this.l=e,this.u=t):this.u=e}Ma(e,t){if(e){var r=Xn(this);t=su(t),r.save();var i=r.canvas,n=0;for(let a of e)r.fillStyle=Nr(t.fillColor,{index:n,from:a}),r.strokeStyle=Nr(t.color,{index:n,from:a}),r.lineWidth=Nr(t.lineWidth,{index:n,from:a}),(e=new Path2D).arc(a.x*i.width,a.y*i.height,Nr(t.radius,{index:n,from:a}),0,2*Math.PI),r.fill(e),r.stroke(e),++n;r.restore()}}La(e,t,r){if(e&&t){var i=Xn(this);r=su(r),i.save();var n=i.canvas,a=0;for(let s of t){i.beginPath(),t=e[s.start];let o=e[s.end];t&&o&&(i.strokeStyle=Nr(r.color,{index:a,from:t,to:o}),i.lineWidth=Nr(r.lineWidth,{index:a,from:t,to:o}),i.moveTo(t.x*n.width,t.y*n.height),i.lineTo(o.x*n.width,o.y*n.height)),++a,i.stroke()}i.restore()}}Ia(e,t){var r=Xn(this);t=su(t),r.save(),r.beginPath(),r.lineWidth=Nr(t.lineWidth,{}),r.strokeStyle=Nr(t.color,{}),r.fillStyle=Nr(t.fillColor,{}),r.moveTo(e.originX,e.originY),r.lineTo(e.originX+e.width,e.originY),r.lineTo(e.originX+e.width,e.originY+e.height),r.lineTo(e.originX,e.originY+e.height),r.lineTo(e.originX,e.originY),r.stroke(),r.fill(),r.restore()}Ja(e,t,r=[0,0,0,255]){this.l?(function(i,n,a,s){var o=aa(i);Lf(i,n,u=>{Pf(i,u,a,s),(u=Xn(i)).drawImage(o.canvas,0,0,u.canvas.width,u.canvas.height)})})(this,e,r,t):Pf(this,e.T(),r,t)}Ka(e,t,r){this.l?(function(i,n,a,s){var o=aa(i);Lf(i,n,u=>{Uf(i,u,a,s),(u=Xn(i)).drawImage(o.canvas,0,0,u.canvas.width,u.canvas.height)})})(this,e,t,r):Uf(this,e.T(),t,r)}close(){this.h?.close(),this.h=void 0,this.i?.close(),this.i=void 0,this.o?.close(),this.o=void 0}};function $r(e,t){switch(t){case 0:return e.h.find(r=>r instanceof ImageData);case 1:return e.h.find(r=>typeof ImageBitmap<"u"&&r instanceof ImageBitmap);case 2:return e.h.find(r=>typeof WebGLTexture<"u"&&r instanceof WebGLTexture);default:throw Error(`Type is not supported: ${t}`)}}function o0(e){var t=$r(e,0);if(!t){t=$n(e);let r=Xs(e),i=new Uint8Array(e.width*e.height*4);Ks(r,t,ss(e)),t.readPixels(0,0,e.width,e.height,t.RGBA,t.UNSIGNED_BYTE,i),Sl(r),t=new ImageData(new Uint8ClampedArray(i.buffer),e.width,e.height),e.h.push(t)}return t}function ss(e){var t=$r(e,2);if(!t){let r=$n(e);t=os(e);let i=$r(e,1)||o0(e);r.texImage2D(r.TEXTURE_2D,0,r.RGBA,r.RGBA,r.UNSIGNED_BYTE,i),Zn(e)}return t}function $n(e){if(!e.canvas)throw Error("Conversion to different image formats require that a canvas is passed when initializing the image.");return e.i||(e.i=Et(e.canvas.getContext("webgl2"),"You cannot use a canvas that is already bound to a different type of rendering context.")),e.i}function Xs(e){return e.l||(e.l=new Ui),e.l}function os(e){var t=$n(e);t.viewport(0,0,e.width,e.height),t.activeTexture(t.TEXTURE0);var r=$r(e,2);return r||(r=li(Xs(e),t),e.h.push(r),e.o=!0),t.bindTexture(t.TEXTURE_2D,r),r}function Zn(e){e.i.bindTexture(e.i.TEXTURE_2D,null)}function Ff(e){var t=$n(e);return ya(Xs(e),t,!0,()=>(function(r,i){var n=r.canvas;if(n.width===r.width&&n.height===r.height)return i();var a=n.width,s=n.height;return n.width=r.width,n.height=r.height,r=i(),n.width=a,n.height=s,r})(e,()=>{if(t.bindFramebuffer(t.FRAMEBUFFER,null),t.clearColor(0,0,0,0),t.clear(t.COLOR_BUFFER_BIT),t.drawArrays(t.TRIANGLE_FAN,0,4),!(e.canvas instanceof OffscreenCanvas))throw Error("Conversion to ImageBitmap requires that the MediaPipe Tasks is initialized with an OffscreenCanvas");return e.canvas.transferToImageBitmap()}))}St.prototype.close=St.prototype.close,St.prototype.drawConfidenceMask=St.prototype.Ka,St.prototype.drawCategoryMask=St.prototype.Ja,St.prototype.drawBoundingBox=St.prototype.Ia,St.prototype.drawConnectors=St.prototype.La,St.prototype.drawLandmarks=St.prototype.Ma,St.lerp=function(e,t,r,i,n){return Df(i*(1-(e-t)/(r-t))+n*(1-(r-e)/(r-t)),i,n)},St.clamp=Df;var _t=class{constructor(e,t,r,i,n,a,s){this.h=e,this.u=t,this.o=r,this.canvas=i,this.l=n,this.width=a,this.height=s,(this.u||this.o)&&--Gf===0&&console.error("You seem to be creating MPImage instances without invoking .close(). This leaks resources.")}Ta(){return!!$r(this,0)}va(){return!!$r(this,1)}X(){return!!$r(this,2)}Qa(){return o0(this)}Pa(){var e=$r(this,1);return e||(ss(this),os(this),e=Ff(this),Zn(this),this.h.push(e),this.u=!0),e}T(){return ss(this)}clone(){var e=[];for(let t of this.h){let r;if(t instanceof ImageData)r=new ImageData(t.data,this.width,this.height);else if(t instanceof WebGLTexture){let i=$n(this),n=Xs(this);i.activeTexture(i.TEXTURE1),r=li(n,i),i.bindTexture(i.TEXTURE_2D,r),i.texImage2D(i.TEXTURE_2D,0,i.RGBA,this.width,this.height,0,i.RGBA,i.UNSIGNED_BYTE,null),i.bindTexture(i.TEXTURE_2D,null),Ks(n,i,r),ya(n,i,!1,()=>{os(this),i.clearColor(0,0,0,0),i.clear(i.COLOR_BUFFER_BIT),i.drawArrays(i.TRIANGLE_FAN,0,4),Zn(this)}),Sl(n),Zn(this)}else{if(!(t instanceof ImageBitmap))throw Error(`Type is not supported: ${t}`);ss(this),os(this),r=Ff(this),Zn(this)}e.push(r)}return new _t(e,this.va(),this.X(),this.canvas,this.l,this.width,this.height)}close(){this.u&&$r(this,1).close(),this.o&&$n(this).deleteTexture($r(this,2)),Gf=-1}};_t.prototype.close=_t.prototype.close,_t.prototype.clone=_t.prototype.clone,_t.prototype.getAsWebGLTexture=_t.prototype.T,_t.prototype.getAsImageBitmap=_t.prototype.Pa,_t.prototype.getAsImageData=_t.prototype.Qa,_t.prototype.hasWebGLTexture=_t.prototype.X,_t.prototype.hasImageBitmap=_t.prototype.va,_t.prototype.hasImageData=_t.prototype.Ta;var Gf=250;function sr(...e){return e.map(([t,r])=>({start:t,end:r}))}var Vf,vE=i0((Vf=r0(t0),class extends Vf{get oa(){return this.j}Da(e,t,r){ae(this,t,i=>{var[n,a]=e0(this,e,i);this.oa._addBoundTextureAsImageToStream(i,n,a,r)})}ha(e,t){br(this,e,t),ae(this,e,r=>{this.oa._attachImageListener(r)})}ia(e,t){si(this,e,t),ae(this,e,r=>{this.oa._attachImageVectorListener(r)})}})),or=class extends vE{};async function Re(e,t,r){return as(e,r.canvas??(El()?void 0:document.createElement("canvas")),t,r)}function u0(e,t,r,i){if(e.o&&i!==void 0){var n=Be(e.baseOptions,$s,3);n?.h()||n?.l()?.h()?(++(n=e.o).h.U,n.i.set(i,performance.now())):(++(n=e.o).h.R,n.i.set(i,performance.now()))}if(e.qa){if(n=new A1,r?.regionOfInterest){if(!e.Ca)throw Error("This task doesn't support region-of-interest.");let a=r.regionOfInterest;if(a.left>=a.right||a.top>=a.bottom)throw Error("Expected RectF with left < right and top < bottom.");if(a.left<0||a.top<0||a.right>1||a.bottom>1)throw Error("Expected RectF values to be in [0,1].");ue(n,1,(a.left+a.right)/2),ue(n,2,(a.top+a.bottom)/2),ue(n,4,a.right-a.left),ue(n,3,a.bottom-a.top)}else ue(n,1,.5),ue(n,2,.5),ue(n,4,1),ue(n,3,1);if(r?.rotationDegrees){if(r?.rotationDegrees%90!=0)throw Error("Expected rotation to be a multiple of 90\xB0.");if(ue(n,5,-Math.PI*r.rotationDegrees/180),r?.rotationDegrees%180!=0){let[a,s]=kl(t);r=$t(n,4)*a/s,ue(n,4,$t(n,3)*s/a),ue(n,3,r)}}e.h.addProtoToStream(n.h(),"mediapipe.NormalizedRect",e.qa,i)}e.h.Da(t,e.Ba,i??performance.now()),e.finishProcessing(i)}function ur(e,t,r){if(e.K)throw Error("Task is not initialized with image mode. 'runningMode' must be set to 'IMAGE'.");u0(e,t,r,e.J+1)}function Cr(e,t,r,i){if(!e.K)throw Error("Task is not initialized with video mode. 'runningMode' must be set to 'VIDEO'.");u0(e,t,r,i)}function xn(e,t,r,i){var n=t.data,a=t.width,s=a*(t=t.height);if((n instanceof Uint8Array||n instanceof Float32Array)&&n.length!==s)throw Error("Unsupported channel count: "+n.length/s);return e=new st([n],r,!1,e.h.j.canvas,e.ea,a,t),i?e.clone():e}var Mt=class extends Ts{constructor(e,t,r,i){super(e),this.h=e,this.Ba=t,this.qa=r,this.Ca=i,this.ea=new Ui,this.K=!1}l(e,t=!0,r=!1,i=!1){if("runningMode"in e){var n=this.K=!!e.runningMode&&e.runningMode!=="IMAGE";ge(this.baseOptions,2,n==null?n:ds(n))}if(e.canvas!==void 0&&this.h.j.canvas!==e.canvas)throw Error("You must create a new task to reset the canvas.");return super.l(e,t,r,i)}close(){this.ea.close(),super.close()}};Mt.prototype.close=Mt.prototype.close;var jt=class extends Mt{constructor(e,t){super(new or(e,t),"image_in","norm_rect_in",!1),this.m={detections:[]},se(e=this.i=new qs,0,1,t=new Qe),ue(this.i,2,.5),ue(this.i,3,.3)}D(){return"FaceDetector"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){return"minDetectionConfidence"in e&&ue(this.i,2,e.minDetectionConfidence??.5),"minSuppressionThreshold"in e&&ue(this.i,3,e.minSuppressionThreshold??.3),this.l(e)}H(e,t){return this.m={detections:[]},ur(this,e,t),this.m}I(e,t,r){return this.m={detections:[]},Cr(this,e,r,t),this.m}u(){var e=new Lt;Ze(e,"image_in"),Ze(e,"norm_rect_in"),Ne(e,"detections");var t=new Dt;Ir(t,Ux,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.face_detector.FaceDetectorGraph"),He(r,"IMAGE:image_in"),He(r,"NORM_RECT:norm_rect_in"),Ie(r,"DETECTIONS:detections"),r.A(t),Zt(e,r),this.h.attachProtoVectorListener("detections",(i,n)=>{for(let a of i)i=I1(a),this.m.detections.push(Z1(i));Q(this,n)}),this.h.attachEmptyPacketListener("detections",i=>{Q(this,i)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};jt.prototype.detectForVideo=jt.prototype.I,jt.prototype.detect=jt.prototype.H,jt.prototype.setOptions=jt.prototype.A,jt.createFromModelPath=async function(e,t){return Re(jt,e,{baseOptions:{modelAssetPath:t}})},jt.createFromModelBuffer=function(e,t){return Re(jt,e,{baseOptions:{modelAssetBuffer:t}})},jt.createFromOptions=function(e,t){return Re(jt,e,t)};var Al=sr([61,146],[146,91],[91,181],[181,84],[84,17],[17,314],[314,405],[405,321],[321,375],[375,291],[61,185],[185,40],[40,39],[39,37],[37,0],[0,267],[267,269],[269,270],[270,409],[409,291],[78,95],[95,88],[88,178],[178,87],[87,14],[14,317],[317,402],[402,318],[318,324],[324,308],[78,191],[191,80],[80,81],[81,82],[82,13],[13,312],[312,311],[311,310],[310,415],[415,308]),Cl=sr([263,249],[249,390],[390,373],[373,374],[374,380],[380,381],[381,382],[382,362],[263,466],[466,388],[388,387],[387,386],[386,385],[385,384],[384,398],[398,362]),Ol=sr([276,283],[283,282],[282,295],[295,285],[300,293],[293,334],[334,296],[296,336]),l0=sr([474,475],[475,476],[476,477],[477,474]),Rl=sr([33,7],[7,163],[163,144],[144,145],[145,153],[153,154],[154,155],[155,133],[33,246],[246,161],[161,160],[160,159],[159,158],[158,157],[157,173],[173,133]),zl=sr([46,53],[53,52],[52,65],[65,55],[70,63],[63,105],[105,66],[66,107]),d0=sr([469,470],[470,471],[471,472],[472,469]),Bl=sr([10,338],[338,297],[297,332],[332,284],[284,251],[251,389],[389,356],[356,454],[454,323],[323,361],[361,288],[288,397],[397,365],[365,379],[379,378],[378,400],[400,377],[377,152],[152,148],[148,176],[176,149],[149,150],[150,136],[136,172],[172,58],[58,132],[132,93],[93,234],[234,127],[127,162],[162,21],[21,54],[54,103],[103,67],[67,109],[109,10]),c0=[...Al,...Cl,...Ol,...Rl,...zl,...Bl],h0=sr([127,34],[34,139],[139,127],[11,0],[0,37],[37,11],[232,231],[231,120],[120,232],[72,37],[37,39],[39,72],[128,121],[121,47],[47,128],[232,121],[121,128],[128,232],[104,69],[69,67],[67,104],[175,171],[171,148],[148,175],[118,50],[50,101],[101,118],[73,39],[39,40],[40,73],[9,151],[151,108],[108,9],[48,115],[115,131],[131,48],[194,204],[204,211],[211,194],[74,40],[40,185],[185,74],[80,42],[42,183],[183,80],[40,92],[92,186],[186,40],[230,229],[229,118],[118,230],[202,212],[212,214],[214,202],[83,18],[18,17],[17,83],[76,61],[61,146],[146,76],[160,29],[29,30],[30,160],[56,157],[157,173],[173,56],[106,204],[204,194],[194,106],[135,214],[214,192],[192,135],[203,165],[165,98],[98,203],[21,71],[71,68],[68,21],[51,45],[45,4],[4,51],[144,24],[24,23],[23,144],[77,146],[146,91],[91,77],[205,50],[50,187],[187,205],[201,200],[200,18],[18,201],[91,106],[106,182],[182,91],[90,91],[91,181],[181,90],[85,84],[84,17],[17,85],[206,203],[203,36],[36,206],[148,171],[171,140],[140,148],[92,40],[40,39],[39,92],[193,189],[189,244],[244,193],[159,158],[158,28],[28,159],[247,246],[246,161],[161,247],[236,3],[3,196],[196,236],[54,68],[68,104],[104,54],[193,168],[168,8],[8,193],[117,228],[228,31],[31,117],[189,193],[193,55],[55,189],[98,97],[97,99],[99,98],[126,47],[47,100],[100,126],[166,79],[79,218],[218,166],[155,154],[154,26],[26,155],[209,49],[49,131],[131,209],[135,136],[136,150],[150,135],[47,126],[126,217],[217,47],[223,52],[52,53],[53,223],[45,51],[51,134],[134,45],[211,170],[170,140],[140,211],[67,69],[69,108],[108,67],[43,106],[106,91],[91,43],[230,119],[119,120],[120,230],[226,130],[130,247],[247,226],[63,53],[53,52],[52,63],[238,20],[20,242],[242,238],[46,70],[70,156],[156,46],[78,62],[62,96],[96,78],[46,53],[53,63],[63,46],[143,34],[34,227],[227,143],[123,117],[117,111],[111,123],[44,125],[125,19],[19,44],[236,134],[134,51],[51,236],[216,206],[206,205],[205,216],[154,153],[153,22],[22,154],[39,37],[37,167],[167,39],[200,201],[201,208],[208,200],[36,142],[142,100],[100,36],[57,212],[212,202],[202,57],[20,60],[60,99],[99,20],[28,158],[158,157],[157,28],[35,226],[226,113],[113,35],[160,159],[159,27],[27,160],[204,202],[202,210],[210,204],[113,225],[225,46],[46,113],[43,202],[202,204],[204,43],[62,76],[76,77],[77,62],[137,123],[123,116],[116,137],[41,38],[38,72],[72,41],[203,129],[129,142],[142,203],[64,98],[98,240],[240,64],[49,102],[102,64],[64,49],[41,73],[73,74],[74,41],[212,216],[216,207],[207,212],[42,74],[74,184],[184,42],[169,170],[170,211],[211,169],[170,149],[149,176],[176,170],[105,66],[66,69],[69,105],[122,6],[6,168],[168,122],[123,147],[147,187],[187,123],[96,77],[77,90],[90,96],[65,55],[55,107],[107,65],[89,90],[90,180],[180,89],[101,100],[100,120],[120,101],[63,105],[105,104],[104,63],[93,137],[137,227],[227,93],[15,86],[86,85],[85,15],[129,102],[102,49],[49,129],[14,87],[87,86],[86,14],[55,8],[8,9],[9,55],[100,47],[47,121],[121,100],[145,23],[23,22],[22,145],[88,89],[89,179],[179,88],[6,122],[122,196],[196,6],[88,95],[95,96],[96,88],[138,172],[172,136],[136,138],[215,58],[58,172],[172,215],[115,48],[48,219],[219,115],[42,80],[80,81],[81,42],[195,3],[3,51],[51,195],[43,146],[146,61],[61,43],[171,175],[175,199],[199,171],[81,82],[82,38],[38,81],[53,46],[46,225],[225,53],[144,163],[163,110],[110,144],[52,65],[65,66],[66,52],[229,228],[228,117],[117,229],[34,127],[127,234],[234,34],[107,108],[108,69],[69,107],[109,108],[108,151],[151,109],[48,64],[64,235],[235,48],[62,78],[78,191],[191,62],[129,209],[209,126],[126,129],[111,35],[35,143],[143,111],[117,123],[123,50],[50,117],[222,65],[65,52],[52,222],[19,125],[125,141],[141,19],[221,55],[55,65],[65,221],[3,195],[195,197],[197,3],[25,7],[7,33],[33,25],[220,237],[237,44],[44,220],[70,71],[71,139],[139,70],[122,193],[193,245],[245,122],[247,130],[130,33],[33,247],[71,21],[21,162],[162,71],[170,169],[169,150],[150,170],[188,174],[174,196],[196,188],[216,186],[186,92],[92,216],[2,97],[97,167],[167,2],[141,125],[125,241],[241,141],[164,167],[167,37],[37,164],[72,38],[38,12],[12,72],[38,82],[82,13],[13,38],[63,68],[68,71],[71,63],[226,35],[35,111],[111,226],[101,50],[50,205],[205,101],[206,92],[92,165],[165,206],[209,198],[198,217],[217,209],[165,167],[167,97],[97,165],[220,115],[115,218],[218,220],[133,112],[112,243],[243,133],[239,238],[238,241],[241,239],[214,135],[135,169],[169,214],[190,173],[173,133],[133,190],[171,208],[208,32],[32,171],[125,44],[44,237],[237,125],[86,87],[87,178],[178,86],[85,86],[86,179],[179,85],[84,85],[85,180],[180,84],[83,84],[84,181],[181,83],[201,83],[83,182],[182,201],[137,93],[93,132],[132,137],[76,62],[62,183],[183,76],[61,76],[76,184],[184,61],[57,61],[61,185],[185,57],[212,57],[57,186],[186,212],[214,207],[207,187],[187,214],[34,143],[143,156],[156,34],[79,239],[239,237],[237,79],[123,137],[137,177],[177,123],[44,1],[1,4],[4,44],[201,194],[194,32],[32,201],[64,102],[102,129],[129,64],[213,215],[215,138],[138,213],[59,166],[166,219],[219,59],[242,99],[99,97],[97,242],[2,94],[94,141],[141,2],[75,59],[59,235],[235,75],[24,110],[110,228],[228,24],[25,130],[130,226],[226,25],[23,24],[24,229],[229,23],[22,23],[23,230],[230,22],[26,22],[22,231],[231,26],[112,26],[26,232],[232,112],[189,190],[190,243],[243,189],[221,56],[56,190],[190,221],[28,56],[56,221],[221,28],[27,28],[28,222],[222,27],[29,27],[27,223],[223,29],[30,29],[29,224],[224,30],[247,30],[30,225],[225,247],[238,79],[79,20],[20,238],[166,59],[59,75],[75,166],[60,75],[75,240],[240,60],[147,177],[177,215],[215,147],[20,79],[79,166],[166,20],[187,147],[147,213],[213,187],[112,233],[233,244],[244,112],[233,128],[128,245],[245,233],[128,114],[114,188],[188,128],[114,217],[217,174],[174,114],[131,115],[115,220],[220,131],[217,198],[198,236],[236,217],[198,131],[131,134],[134,198],[177,132],[132,58],[58,177],[143,35],[35,124],[124,143],[110,163],[163,7],[7,110],[228,110],[110,25],[25,228],[356,389],[389,368],[368,356],[11,302],[302,267],[267,11],[452,350],[350,349],[349,452],[302,303],[303,269],[269,302],[357,343],[343,277],[277,357],[452,453],[453,357],[357,452],[333,332],[332,297],[297,333],[175,152],[152,377],[377,175],[347,348],[348,330],[330,347],[303,304],[304,270],[270,303],[9,336],[336,337],[337,9],[278,279],[279,360],[360,278],[418,262],[262,431],[431,418],[304,408],[408,409],[409,304],[310,415],[415,407],[407,310],[270,409],[409,410],[410,270],[450,348],[348,347],[347,450],[422,430],[430,434],[434,422],[313,314],[314,17],[17,313],[306,307],[307,375],[375,306],[387,388],[388,260],[260,387],[286,414],[414,398],[398,286],[335,406],[406,418],[418,335],[364,367],[367,416],[416,364],[423,358],[358,327],[327,423],[251,284],[284,298],[298,251],[281,5],[5,4],[4,281],[373,374],[374,253],[253,373],[307,320],[320,321],[321,307],[425,427],[427,411],[411,425],[421,313],[313,18],[18,421],[321,405],[405,406],[406,321],[320,404],[404,405],[405,320],[315,16],[16,17],[17,315],[426,425],[425,266],[266,426],[377,400],[400,369],[369,377],[322,391],[391,269],[269,322],[417,465],[465,464],[464,417],[386,257],[257,258],[258,386],[466,260],[260,388],[388,466],[456,399],[399,419],[419,456],[284,332],[332,333],[333,284],[417,285],[285,8],[8,417],[346,340],[340,261],[261,346],[413,441],[441,285],[285,413],[327,460],[460,328],[328,327],[355,371],[371,329],[329,355],[392,439],[439,438],[438,392],[382,341],[341,256],[256,382],[429,420],[420,360],[360,429],[364,394],[394,379],[379,364],[277,343],[343,437],[437,277],[443,444],[444,283],[283,443],[275,440],[440,363],[363,275],[431,262],[262,369],[369,431],[297,338],[338,337],[337,297],[273,375],[375,321],[321,273],[450,451],[451,349],[349,450],[446,342],[342,467],[467,446],[293,334],[334,282],[282,293],[458,461],[461,462],[462,458],[276,353],[353,383],[383,276],[308,324],[324,325],[325,308],[276,300],[300,293],[293,276],[372,345],[345,447],[447,372],[352,345],[345,340],[340,352],[274,1],[1,19],[19,274],[456,248],[248,281],[281,456],[436,427],[427,425],[425,436],[381,256],[256,252],[252,381],[269,391],[391,393],[393,269],[200,199],[199,428],[428,200],[266,330],[330,329],[329,266],[287,273],[273,422],[422,287],[250,462],[462,328],[328,250],[258,286],[286,384],[384,258],[265,353],[353,342],[342,265],[387,259],[259,257],[257,387],[424,431],[431,430],[430,424],[342,353],[353,276],[276,342],[273,335],[335,424],[424,273],[292,325],[325,307],[307,292],[366,447],[447,345],[345,366],[271,303],[303,302],[302,271],[423,266],[266,371],[371,423],[294,455],[455,460],[460,294],[279,278],[278,294],[294,279],[271,272],[272,304],[304,271],[432,434],[434,427],[427,432],[272,407],[407,408],[408,272],[394,430],[430,431],[431,394],[395,369],[369,400],[400,395],[334,333],[333,299],[299,334],[351,417],[417,168],[168,351],[352,280],[280,411],[411,352],[325,319],[319,320],[320,325],[295,296],[296,336],[336,295],[319,403],[403,404],[404,319],[330,348],[348,349],[349,330],[293,298],[298,333],[333,293],[323,454],[454,447],[447,323],[15,16],[16,315],[315,15],[358,429],[429,279],[279,358],[14,15],[15,316],[316,14],[285,336],[336,9],[9,285],[329,349],[349,350],[350,329],[374,380],[380,252],[252,374],[318,402],[402,403],[403,318],[6,197],[197,419],[419,6],[318,319],[319,325],[325,318],[367,364],[364,365],[365,367],[435,367],[367,397],[397,435],[344,438],[438,439],[439,344],[272,271],[271,311],[311,272],[195,5],[5,281],[281,195],[273,287],[287,291],[291,273],[396,428],[428,199],[199,396],[311,271],[271,268],[268,311],[283,444],[444,445],[445,283],[373,254],[254,339],[339,373],[282,334],[334,296],[296,282],[449,347],[347,346],[346,449],[264,447],[447,454],[454,264],[336,296],[296,299],[299,336],[338,10],[10,151],[151,338],[278,439],[439,455],[455,278],[292,407],[407,415],[415,292],[358,371],[371,355],[355,358],[340,345],[345,372],[372,340],[346,347],[347,280],[280,346],[442,443],[443,282],[282,442],[19,94],[94,370],[370,19],[441,442],[442,295],[295,441],[248,419],[419,197],[197,248],[263,255],[255,359],[359,263],[440,275],[275,274],[274,440],[300,383],[383,368],[368,300],[351,412],[412,465],[465,351],[263,467],[467,466],[466,263],[301,368],[368,389],[389,301],[395,378],[378,379],[379,395],[412,351],[351,419],[419,412],[436,426],[426,322],[322,436],[2,164],[164,393],[393,2],[370,462],[462,461],[461,370],[164,0],[0,267],[267,164],[302,11],[11,12],[12,302],[268,12],[12,13],[13,268],[293,300],[300,301],[301,293],[446,261],[261,340],[340,446],[330,266],[266,425],[425,330],[426,423],[423,391],[391,426],[429,355],[355,437],[437,429],[391,327],[327,326],[326,391],[440,457],[457,438],[438,440],[341,382],[382,362],[362,341],[459,457],[457,461],[461,459],[434,430],[430,394],[394,434],[414,463],[463,362],[362,414],[396,369],[369,262],[262,396],[354,461],[461,457],[457,354],[316,403],[403,402],[402,316],[315,404],[404,403],[403,315],[314,405],[405,404],[404,314],[313,406],[406,405],[405,313],[421,418],[418,406],[406,421],[366,401],[401,361],[361,366],[306,408],[408,407],[407,306],[291,409],[409,408],[408,291],[287,410],[410,409],[409,287],[432,436],[436,410],[410,432],[434,416],[416,411],[411,434],[264,368],[368,383],[383,264],[309,438],[438,457],[457,309],[352,376],[376,401],[401,352],[274,275],[275,4],[4,274],[421,428],[428,262],[262,421],[294,327],[327,358],[358,294],[433,416],[416,367],[367,433],[289,455],[455,439],[439,289],[462,370],[370,326],[326,462],[2,326],[326,370],[370,2],[305,460],[460,455],[455,305],[254,449],[449,448],[448,254],[255,261],[261,446],[446,255],[253,450],[450,449],[449,253],[252,451],[451,450],[450,252],[256,452],[452,451],[451,256],[341,453],[453,452],[452,341],[413,464],[464,463],[463,413],[441,413],[413,414],[414,441],[258,442],[442,441],[441,258],[257,443],[443,442],[442,257],[259,444],[444,443],[443,259],[260,445],[445,444],[444,260],[467,342],[342,445],[445,467],[459,458],[458,250],[250,459],[289,392],[392,290],[290,289],[290,328],[328,460],[460,290],[376,433],[433,435],[435,376],[250,290],[290,392],[392,250],[411,416],[416,433],[433,411],[341,463],[463,464],[464,341],[453,464],[464,465],[465,453],[357,465],[465,412],[412,357],[343,412],[412,399],[399,343],[360,363],[363,440],[440,360],[437,399],[399,456],[456,437],[420,456],[456,363],[363,420],[401,435],[435,288],[288,401],[372,383],[383,353],[353,372],[339,255],[255,249],[249,339],[448,261],[261,255],[255,448],[133,243],[243,190],[190,133],[133,155],[155,112],[112,133],[33,246],[246,247],[247,33],[33,130],[130,25],[25,33],[398,384],[384,286],[286,398],[362,398],[398,414],[414,362],[362,463],[463,341],[341,362],[263,359],[359,467],[467,263],[263,249],[249,255],[255,263],[466,467],[467,260],[260,466],[75,60],[60,166],[166,75],[238,239],[239,79],[79,238],[162,127],[127,139],[139,162],[72,11],[11,37],[37,72],[121,232],[232,120],[120,121],[73,72],[72,39],[39,73],[114,128],[128,47],[47,114],[233,232],[232,128],[128,233],[103,104],[104,67],[67,103],[152,175],[175,148],[148,152],[119,118],[118,101],[101,119],[74,73],[73,40],[40,74],[107,9],[9,108],[108,107],[49,48],[48,131],[131,49],[32,194],[194,211],[211,32],[184,74],[74,185],[185,184],[191,80],[80,183],[183,191],[185,40],[40,186],[186,185],[119,230],[230,118],[118,119],[210,202],[202,214],[214,210],[84,83],[83,17],[17,84],[77,76],[76,146],[146,77],[161,160],[160,30],[30,161],[190,56],[56,173],[173,190],[182,106],[106,194],[194,182],[138,135],[135,192],[192,138],[129,203],[203,98],[98,129],[54,21],[21,68],[68,54],[5,51],[51,4],[4,5],[145,144],[144,23],[23,145],[90,77],[77,91],[91,90],[207,205],[205,187],[187,207],[83,201],[201,18],[18,83],[181,91],[91,182],[182,181],[180,90],[90,181],[181,180],[16,85],[85,17],[17,16],[205,206],[206,36],[36,205],[176,148],[148,140],[140,176],[165,92],[92,39],[39,165],[245,193],[193,244],[244,245],[27,159],[159,28],[28,27],[30,247],[247,161],[161,30],[174,236],[236,196],[196,174],[103,54],[54,104],[104,103],[55,193],[193,8],[8,55],[111,117],[117,31],[31,111],[221,189],[189,55],[55,221],[240,98],[98,99],[99,240],[142,126],[126,100],[100,142],[219,166],[166,218],[218,219],[112,155],[155,26],[26,112],[198,209],[209,131],[131,198],[169,135],[135,150],[150,169],[114,47],[47,217],[217,114],[224,223],[223,53],[53,224],[220,45],[45,134],[134,220],[32,211],[211,140],[140,32],[109,67],[67,108],[108,109],[146,43],[43,91],[91,146],[231,230],[230,120],[120,231],[113,226],[226,247],[247,113],[105,63],[63,52],[52,105],[241,238],[238,242],[242,241],[124,46],[46,156],[156,124],[95,78],[78,96],[96,95],[70,46],[46,63],[63,70],[116,143],[143,227],[227,116],[116,123],[123,111],[111,116],[1,44],[44,19],[19,1],[3,236],[236,51],[51,3],[207,216],[216,205],[205,207],[26,154],[154,22],[22,26],[165,39],[39,167],[167,165],[199,200],[200,208],[208,199],[101,36],[36,100],[100,101],[43,57],[57,202],[202,43],[242,20],[20,99],[99,242],[56,28],[28,157],[157,56],[124,35],[35,113],[113,124],[29,160],[160,27],[27,29],[211,204],[204,210],[210,211],[124,113],[113,46],[46,124],[106,43],[43,204],[204,106],[96,62],[62,77],[77,96],[227,137],[137,116],[116,227],[73,41],[41,72],[72,73],[36,203],[203,142],[142,36],[235,64],[64,240],[240,235],[48,49],[49,64],[64,48],[42,41],[41,74],[74,42],[214,212],[212,207],[207,214],[183,42],[42,184],[184,183],[210,169],[169,211],[211,210],[140,170],[170,176],[176,140],[104,105],[105,69],[69,104],[193,122],[122,168],[168,193],[50,123],[123,187],[187,50],[89,96],[96,90],[90,89],[66,65],[65,107],[107,66],[179,89],[89,180],[180,179],[119,101],[101,120],[120,119],[68,63],[63,104],[104,68],[234,93],[93,227],[227,234],[16,15],[15,85],[85,16],[209,129],[129,49],[49,209],[15,14],[14,86],[86,15],[107,55],[55,9],[9,107],[120,100],[100,121],[121,120],[153,145],[145,22],[22,153],[178,88],[88,179],[179,178],[197,6],[6,196],[196,197],[89,88],[88,96],[96,89],[135,138],[138,136],[136,135],[138,215],[215,172],[172,138],[218,115],[115,219],[219,218],[41,42],[42,81],[81,41],[5,195],[195,51],[51,5],[57,43],[43,61],[61,57],[208,171],[171,199],[199,208],[41,81],[81,38],[38,41],[224,53],[53,225],[225,224],[24,144],[144,110],[110,24],[105,52],[52,66],[66,105],[118,229],[229,117],[117,118],[227,34],[34,234],[234,227],[66,107],[107,69],[69,66],[10,109],[109,151],[151,10],[219,48],[48,235],[235,219],[183,62],[62,191],[191,183],[142,129],[129,126],[126,142],[116,111],[111,143],[143,116],[118,117],[117,50],[50,118],[223,222],[222,52],[52,223],[94,19],[19,141],[141,94],[222,221],[221,65],[65,222],[196,3],[3,197],[197,196],[45,220],[220,44],[44,45],[156,70],[70,139],[139,156],[188,122],[122,245],[245,188],[139,71],[71,162],[162,139],[149,170],[170,150],[150,149],[122,188],[188,196],[196,122],[206,216],[216,92],[92,206],[164,2],[2,167],[167,164],[242,141],[141,241],[241,242],[0,164],[164,37],[37,0],[11,72],[72,12],[12,11],[12,38],[38,13],[13,12],[70,63],[63,71],[71,70],[31,226],[226,111],[111,31],[36,101],[101,205],[205,36],[203,206],[206,165],[165,203],[126,209],[209,217],[217,126],[98,165],[165,97],[97,98],[237,220],[220,218],[218,237],[237,239],[239,241],[241,237],[210,214],[214,169],[169,210],[140,171],[171,32],[32,140],[241,125],[125,237],[237,241],[179,86],[86,178],[178,179],[180,85],[85,179],[179,180],[181,84],[84,180],[180,181],[182,83],[83,181],[181,182],[194,201],[201,182],[182,194],[177,137],[137,132],[132,177],[184,76],[76,183],[183,184],[185,61],[61,184],[184,185],[186,57],[57,185],[185,186],[216,212],[212,186],[186,216],[192,214],[214,187],[187,192],[139,34],[34,156],[156,139],[218,79],[79,237],[237,218],[147,123],[123,177],[177,147],[45,44],[44,4],[4,45],[208,201],[201,32],[32,208],[98,64],[64,129],[129,98],[192,213],[213,138],[138,192],[235,59],[59,219],[219,235],[141,242],[242,97],[97,141],[97,2],[2,141],[141,97],[240,75],[75,235],[235,240],[229,24],[24,228],[228,229],[31,25],[25,226],[226,31],[230,23],[23,229],[229,230],[231,22],[22,230],[230,231],[232,26],[26,231],[231,232],[233,112],[112,232],[232,233],[244,189],[189,243],[243,244],[189,221],[221,190],[190,189],[222,28],[28,221],[221,222],[223,27],[27,222],[222,223],[224,29],[29,223],[223,224],[225,30],[30,224],[224,225],[113,247],[247,225],[225,113],[99,60],[60,240],[240,99],[213,147],[147,215],[215,213],[60,20],[20,166],[166,60],[192,187],[187,213],[213,192],[243,112],[112,244],[244,243],[244,233],[233,245],[245,244],[245,128],[128,188],[188,245],[188,114],[114,174],[174,188],[134,131],[131,220],[220,134],[174,217],[217,236],[236,174],[236,198],[198,134],[134,236],[215,177],[177,58],[58,215],[156,143],[143,124],[124,156],[25,110],[110,7],[7,25],[31,228],[228,25],[25,31],[264,356],[356,368],[368,264],[0,11],[11,267],[267,0],[451,452],[452,349],[349,451],[267,302],[302,269],[269,267],[350,357],[357,277],[277,350],[350,452],[452,357],[357,350],[299,333],[333,297],[297,299],[396,175],[175,377],[377,396],[280,347],[347,330],[330,280],[269,303],[303,270],[270,269],[151,9],[9,337],[337,151],[344,278],[278,360],[360,344],[424,418],[418,431],[431,424],[270,304],[304,409],[409,270],[272,310],[310,407],[407,272],[322,270],[270,410],[410,322],[449,450],[450,347],[347,449],[432,422],[422,434],[434,432],[18,313],[313,17],[17,18],[291,306],[306,375],[375,291],[259,387],[387,260],[260,259],[424,335],[335,418],[418,424],[434,364],[364,416],[416,434],[391,423],[423,327],[327,391],[301,251],[251,298],[298,301],[275,281],[281,4],[4,275],[254,373],[373,253],[253,254],[375,307],[307,321],[321,375],[280,425],[425,411],[411,280],[200,421],[421,18],[18,200],[335,321],[321,406],[406,335],[321,320],[320,405],[405,321],[314,315],[315,17],[17,314],[423,426],[426,266],[266,423],[396,377],[377,369],[369,396],[270,322],[322,269],[269,270],[413,417],[417,464],[464,413],[385,386],[386,258],[258,385],[248,456],[456,419],[419,248],[298,284],[284,333],[333,298],[168,417],[417,8],[8,168],[448,346],[346,261],[261,448],[417,413],[413,285],[285,417],[326,327],[327,328],[328,326],[277,355],[355,329],[329,277],[309,392],[392,438],[438,309],[381,382],[382,256],[256,381],[279,429],[429,360],[360,279],[365,364],[364,379],[379,365],[355,277],[277,437],[437,355],[282,443],[443,283],[283,282],[281,275],[275,363],[363,281],[395,431],[431,369],[369,395],[299,297],[297,337],[337,299],[335,273],[273,321],[321,335],[348,450],[450,349],[349,348],[359,446],[446,467],[467,359],[283,293],[293,282],[282,283],[250,458],[458,462],[462,250],[300,276],[276,383],[383,300],[292,308],[308,325],[325,292],[283,276],[276,293],[293,283],[264,372],[372,447],[447,264],[346,352],[352,340],[340,346],[354,274],[274,19],[19,354],[363,456],[456,281],[281,363],[426,436],[436,425],[425,426],[380,381],[381,252],[252,380],[267,269],[269,393],[393,267],[421,200],[200,428],[428,421],[371,266],[266,329],[329,371],[432,287],[287,422],[422,432],[290,250],[250,328],[328,290],[385,258],[258,384],[384,385],[446,265],[265,342],[342,446],[386,387],[387,257],[257,386],[422,424],[424,430],[430,422],[445,342],[342,276],[276,445],[422,273],[273,424],[424,422],[306,292],[292,307],[307,306],[352,366],[366,345],[345,352],[268,271],[271,302],[302,268],[358,423],[423,371],[371,358],[327,294],[294,460],[460,327],[331,279],[279,294],[294,331],[303,271],[271,304],[304,303],[436,432],[432,427],[427,436],[304,272],[272,408],[408,304],[395,394],[394,431],[431,395],[378,395],[395,400],[400,378],[296,334],[334,299],[299,296],[6,351],[351,168],[168,6],[376,352],[352,411],[411,376],[307,325],[325,320],[320,307],[285,295],[295,336],[336,285],[320,319],[319,404],[404,320],[329,330],[330,349],[349,329],[334,293],[293,333],[333,334],[366,323],[323,447],[447,366],[316,15],[15,315],[315,316],[331,358],[358,279],[279,331],[317,14],[14,316],[316,317],[8,285],[285,9],[9,8],[277,329],[329,350],[350,277],[253,374],[374,252],[252,253],[319,318],[318,403],[403,319],[351,6],[6,419],[419,351],[324,318],[318,325],[325,324],[397,367],[367,365],[365,397],[288,435],[435,397],[397,288],[278,344],[344,439],[439,278],[310,272],[272,311],[311,310],[248,195],[195,281],[281,248],[375,273],[273,291],[291,375],[175,396],[396,199],[199,175],[312,311],[311,268],[268,312],[276,283],[283,445],[445,276],[390,373],[373,339],[339,390],[295,282],[282,296],[296,295],[448,449],[449,346],[346,448],[356,264],[264,454],[454,356],[337,336],[336,299],[299,337],[337,338],[338,151],[151,337],[294,278],[278,455],[455,294],[308,292],[292,415],[415,308],[429,358],[358,355],[355,429],[265,340],[340,372],[372,265],[352,346],[346,280],[280,352],[295,442],[442,282],[282,295],[354,19],[19,370],[370,354],[285,441],[441,295],[295,285],[195,248],[248,197],[197,195],[457,440],[440,274],[274,457],[301,300],[300,368],[368,301],[417,351],[351,465],[465,417],[251,301],[301,389],[389,251],[394,395],[395,379],[379,394],[399,412],[412,419],[419,399],[410,436],[436,322],[322,410],[326,2],[2,393],[393,326],[354,370],[370,461],[461,354],[393,164],[164,267],[267,393],[268,302],[302,12],[12,268],[312,268],[268,13],[13,312],[298,293],[293,301],[301,298],[265,446],[446,340],[340,265],[280,330],[330,425],[425,280],[322,426],[426,391],[391,322],[420,429],[429,437],[437,420],[393,391],[391,326],[326,393],[344,440],[440,438],[438,344],[458,459],[459,461],[461,458],[364,434],[434,394],[394,364],[428,396],[396,262],[262,428],[274,354],[354,457],[457,274],[317,316],[316,402],[402,317],[316,315],[315,403],[403,316],[315,314],[314,404],[404,315],[314,313],[313,405],[405,314],[313,421],[421,406],[406,313],[323,366],[366,361],[361,323],[292,306],[306,407],[407,292],[306,291],[291,408],[408,306],[291,287],[287,409],[409,291],[287,432],[432,410],[410,287],[427,434],[434,411],[411,427],[372,264],[264,383],[383,372],[459,309],[309,457],[457,459],[366,352],[352,401],[401,366],[1,274],[274,4],[4,1],[418,421],[421,262],[262,418],[331,294],[294,358],[358,331],[435,433],[433,367],[367,435],[392,289],[289,439],[439,392],[328,462],[462,326],[326,328],[94,2],[2,370],[370,94],[289,305],[305,455],[455,289],[339,254],[254,448],[448,339],[359,255],[255,446],[446,359],[254,253],[253,449],[449,254],[253,252],[252,450],[450,253],[252,256],[256,451],[451,252],[256,341],[341,452],[452,256],[414,413],[413,463],[463,414],[286,441],[441,414],[414,286],[286,258],[258,441],[441,286],[258,257],[257,442],[442,258],[257,259],[259,443],[443,257],[259,260],[260,444],[444,259],[260,467],[467,445],[445,260],[309,459],[459,250],[250,309],[305,289],[289,290],[290,305],[305,290],[290,460],[460,305],[401,376],[376,435],[435,401],[309,250],[250,392],[392,309],[376,411],[411,433],[433,376],[453,341],[341,464],[464,453],[357,453],[453,465],[465,357],[343,357],[357,412],[412,343],[437,343],[343,399],[399,437],[344,360],[360,440],[440,344],[420,437],[437,456],[456,420],[360,420],[420,363],[363,360],[361,401],[401,288],[288,361],[265,372],[372,353],[353,265],[390,339],[339,249],[249,390],[339,448],[448,255],[255,339]);function Wf(e){e.m={faceLandmarks:[],faceBlendshapes:[],facialTransformationMatrixes:[]}}var ze=class extends Mt{constructor(e,t){super(new or(e,t),"image_in","norm_rect",!1),this.m={faceLandmarks:[],faceBlendshapes:[],facialTransformationMatrixes:[]},this.outputFacialTransformationMatrixes=this.outputFaceBlendshapes=!1,se(e=this.i=new z1,0,1,t=new Qe),this.C=new R1,se(this.i,0,3,this.C),this.v=new qs,se(this.i,0,2,this.v),Tr(this.v,4,1),ue(this.v,2,.5),ue(this.C,2,.5),ue(this.i,4,.5)}D(){return"FaceLandmarker"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){return"numFaces"in e&&Tr(this.v,4,e.numFaces??1),"minFaceDetectionConfidence"in e&&ue(this.v,2,e.minFaceDetectionConfidence??.5),"minTrackingConfidence"in e&&ue(this.i,4,e.minTrackingConfidence??.5),"minFacePresenceConfidence"in e&&ue(this.C,2,e.minFacePresenceConfidence??.5),"outputFaceBlendshapes"in e&&(this.outputFaceBlendshapes=!!e.outputFaceBlendshapes),"outputFacialTransformationMatrixes"in e&&(this.outputFacialTransformationMatrixes=!!e.outputFacialTransformationMatrixes),this.l(e)}H(e,t){return Wf(this),ur(this,e,t),this.m}I(e,t,r){return Wf(this),Cr(this,e,r,t),this.m}u(){var e=new Lt;Ze(e,"image_in"),Ze(e,"norm_rect"),Ne(e,"face_landmarks");var t=new Dt;Ir(t,Gx,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.face_landmarker.FaceLandmarkerGraph"),He(r,"IMAGE:image_in"),He(r,"NORM_RECT:norm_rect"),Ie(r,"NORM_LANDMARKS:face_landmarks"),r.A(t),Zt(e,r),this.h.attachProtoVectorListener("face_landmarks",(i,n)=>{for(let a of i)i=ma(a),this.m.faceLandmarks.push(ga(i));Q(this,n)}),this.h.attachEmptyPacketListener("face_landmarks",i=>{Q(this,i)}),this.outputFaceBlendshapes&&(Ne(e,"blendshapes"),Ie(r,"BLENDSHAPES:blendshapes"),this.h.attachProtoVectorListener("blendshapes",(i,n)=>{if(this.outputFaceBlendshapes)for(let a of i)i=Ws(a),this.m.faceBlendshapes.push(xl(i.h()??[]));Q(this,n)}),this.h.attachEmptyPacketListener("blendshapes",i=>{Q(this,i)})),this.outputFacialTransformationMatrixes&&(Ne(e,"face_geometry"),Ie(r,"FACE_GEOMETRY:face_geometry"),this.h.attachProtoVectorListener("face_geometry",(i,n)=>{if(this.outputFacialTransformationMatrixes)for(let a of i)(i=Be(i=Fx(a),Cx,2))&&this.m.facialTransformationMatrixes.push({rows:Xt(i,1)??0??0,columns:Xt(i,2)??0??0,data:Ti(i,3,Bt).slice()??[]});Q(this,n)}),this.h.attachEmptyPacketListener("face_geometry",i=>{Q(this,i)})),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};ze.prototype.detectForVideo=ze.prototype.I,ze.prototype.detect=ze.prototype.H,ze.prototype.setOptions=ze.prototype.A,ze.createFromModelPath=function(e,t){return Re(ze,e,{baseOptions:{modelAssetPath:t}})},ze.createFromModelBuffer=function(e,t){return Re(ze,e,{baseOptions:{modelAssetBuffer:t}})},ze.createFromOptions=function(e,t){return Re(ze,e,t)},ze.FACE_LANDMARKS_LIPS=Al,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_LIPS",ze.FACE_LANDMARKS_LIPS),ze.FACE_LANDMARKS_LEFT_EYE=Cl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_LEFT_EYE",ze.FACE_LANDMARKS_LEFT_EYE),ze.FACE_LANDMARKS_LEFT_EYEBROW=Ol,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_LEFT_EYEBROW",ze.FACE_LANDMARKS_LEFT_EYEBROW),ze.FACE_LANDMARKS_LEFT_IRIS=l0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_LEFT_IRIS",ze.FACE_LANDMARKS_LEFT_IRIS),ze.FACE_LANDMARKS_RIGHT_EYE=Rl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_RIGHT_EYE",ze.FACE_LANDMARKS_RIGHT_EYE),ze.FACE_LANDMARKS_RIGHT_EYEBROW=zl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_RIGHT_EYEBROW",ze.FACE_LANDMARKS_RIGHT_EYEBROW),ze.FACE_LANDMARKS_RIGHT_IRIS=d0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_RIGHT_IRIS",ze.FACE_LANDMARKS_RIGHT_IRIS),ze.FACE_LANDMARKS_FACE_OVAL=Bl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_FACE_OVAL",ze.FACE_LANDMARKS_FACE_OVAL),ze.FACE_LANDMARKS_CONTOURS=c0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_CONTOURS",ze.FACE_LANDMARKS_CONTOURS),ze.FACE_LANDMARKS_TESSELATION=h0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$face_landmarker$face_landmarker.FaceLandmarker.FACE_LANDMARKS_TESSELATION",ze.FACE_LANDMARKS_TESSELATION);var Nl=sr([0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[0,17],[17,18],[18,19],[19,20]);function qf(e){e.gestures=[],e.landmarks=[],e.worldLandmarks=[],e.handedness=[]}function jf(e){return e.gestures.length===0?{gestures:[],landmarks:[],worldLandmarks:[],handedness:[],handednesses:[]}:{gestures:e.gestures,landmarks:e.landmarks,worldLandmarks:e.worldLandmarks,handedness:e.handedness,handednesses:e.handedness}}function Hf(e,t=!0){var r=[];for(let n of e){var i=Ws(n);e=[];for(let a of i.h())i=t&&Xt(a,1)!=null?Xt(a,1)??0:-1,e.push({score:$t(a,2)??0,index:i,categoryName:vt(je(a,3))??""??"",displayName:vt(je(a,4))??""??""});r.push(e)}return r}var It=class extends Mt{constructor(e,t){super(new or(e,t),"image_in","norm_rect",!1),this.gestures=[],this.landmarks=[],this.worldLandmarks=[],this.handedness=[],se(e=this.m=new M1,0,1,t=new Qe),this.v=new wl,se(this.m,0,2,this.v),this.G=new _l,se(this.v,0,3,this.G),this.C=new N1,se(this.v,0,2,this.C),this.i=new Vx,se(this.m,0,3,this.i),ue(this.C,2,.5),ue(this.v,4,.5),ue(this.G,2,.5)}D(){return"GestureRecognizer"}get baseOptions(){return Be(this.m,Qe,1)}set baseOptions(e){se(this.m,0,1,e)}A(e){if(Tr(this.C,3,e.numHands??1),"minHandDetectionConfidence"in e&&ue(this.C,2,e.minHandDetectionConfidence??.5),"minTrackingConfidence"in e&&ue(this.v,4,e.minTrackingConfidence??.5),"minHandPresenceConfidence"in e&&ue(this.G,2,e.minHandPresenceConfidence??.5),e.cannedGesturesClassifierOptions){var t=new on,r=t,i=Eu(e.cannedGesturesClassifierOptions,Be(this.i,on,3)?.l());se(r,0,2,i),se(this.i,0,3,t)}else e.cannedGesturesClassifierOptions===void 0&&Be(this.i,on,3)?.h();return e.customGesturesClassifierOptions?(se(r=t=new on,0,2,i=Eu(e.customGesturesClassifierOptions,Be(this.i,on,4)?.l())),se(this.i,0,4,t)):e.customGesturesClassifierOptions===void 0&&Be(this.i,on,4)?.h(),this.l(e)}Xa(e,t){return qf(this),ur(this,e,t),jf(this)}Ya(e,t,r){return qf(this),Cr(this,e,r,t),jf(this)}u(){var e=new Lt;Ze(e,"image_in"),Ze(e,"norm_rect"),Ne(e,"hand_gestures"),Ne(e,"hand_landmarks"),Ne(e,"world_hand_landmarks"),Ne(e,"handedness");var t=new Dt;Ir(t,Wx,this.m);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.gesture_recognizer.GestureRecognizerGraph"),He(r,"IMAGE:image_in"),He(r,"NORM_RECT:norm_rect"),Ie(r,"HAND_GESTURES:hand_gestures"),Ie(r,"LANDMARKS:hand_landmarks"),Ie(r,"WORLD_LANDMARKS:world_hand_landmarks"),Ie(r,"HANDEDNESS:handedness"),r.A(t),Zt(e,r),this.h.attachProtoVectorListener("hand_landmarks",(i,n)=>{for(let a of i)i=ma(a),this.landmarks.push(ga(i));Q(this,n)}),this.h.attachEmptyPacketListener("hand_landmarks",i=>{Q(this,i)}),this.h.attachProtoVectorListener("world_hand_landmarks",(i,n)=>{for(let a of i)i=dn(a),this.worldLandmarks.push(cn(i));Q(this,n)}),this.h.attachEmptyPacketListener("world_hand_landmarks",i=>{Q(this,i)}),this.h.attachProtoVectorListener("hand_gestures",(i,n)=>{this.gestures.push(...Hf(i,!1)),Q(this,n)}),this.h.attachEmptyPacketListener("hand_gestures",i=>{Q(this,i)}),this.h.attachProtoVectorListener("handedness",(i,n)=>{this.handedness.push(...Hf(i)),Q(this,n)}),this.h.attachEmptyPacketListener("handedness",i=>{Q(this,i)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};function Kf(e){return{landmarks:e.landmarks,worldLandmarks:e.worldLandmarks,handednesses:e.handedness,handedness:e.handedness}}It.prototype.recognizeForVideo=It.prototype.Ya,It.prototype.recognize=It.prototype.Xa,It.prototype.setOptions=It.prototype.A,It.createFromModelPath=function(e,t){return Re(It,e,{baseOptions:{modelAssetPath:t}})},It.createFromModelBuffer=function(e,t){return Re(It,e,{baseOptions:{modelAssetBuffer:t}})},It.createFromOptions=function(e,t){return Re(It,e,t)},It.HAND_CONNECTIONS=Nl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$gesture_recognizer$gesture_recognizer.GestureRecognizer.HAND_CONNECTIONS",It.HAND_CONNECTIONS);var wt=class extends Mt{constructor(e,t){super(new or(e,t),"image_in","norm_rect",!1),this.landmarks=[],this.worldLandmarks=[],this.handedness=[],se(e=this.i=new wl,0,1,t=new Qe),this.v=new _l,se(this.i,0,3,this.v),this.m=new N1,se(this.i,0,2,this.m),Tr(this.m,3,1),ue(this.m,2,.5),ue(this.v,2,.5),ue(this.i,4,.5)}D(){return"HandLandmarker"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){return"numHands"in e&&Tr(this.m,3,e.numHands??1),"minHandDetectionConfidence"in e&&ue(this.m,2,e.minHandDetectionConfidence??.5),"minTrackingConfidence"in e&&ue(this.i,4,e.minTrackingConfidence??.5),"minHandPresenceConfidence"in e&&ue(this.v,2,e.minHandPresenceConfidence??.5),this.l(e)}H(e,t){return this.landmarks=[],this.worldLandmarks=[],this.handedness=[],ur(this,e,t),Kf(this)}I(e,t,r){return this.landmarks=[],this.worldLandmarks=[],this.handedness=[],Cr(this,e,r,t),Kf(this)}u(){var e=new Lt;Ze(e,"image_in"),Ze(e,"norm_rect"),Ne(e,"hand_landmarks"),Ne(e,"world_hand_landmarks"),Ne(e,"handedness");var t=new Dt;Ir(t,qx,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.hand_landmarker.HandLandmarkerGraph"),He(r,"IMAGE:image_in"),He(r,"NORM_RECT:norm_rect"),Ie(r,"LANDMARKS:hand_landmarks"),Ie(r,"WORLD_LANDMARKS:world_hand_landmarks"),Ie(r,"HANDEDNESS:handedness"),r.A(t),Zt(e,r),this.h.attachProtoVectorListener("hand_landmarks",(i,n)=>{for(let a of i)i=ma(a),this.landmarks.push(ga(i));Q(this,n)}),this.h.attachEmptyPacketListener("hand_landmarks",i=>{Q(this,i)}),this.h.attachProtoVectorListener("world_hand_landmarks",(i,n)=>{for(let a of i)i=dn(a),this.worldLandmarks.push(cn(i));Q(this,n)}),this.h.attachEmptyPacketListener("world_hand_landmarks",i=>{Q(this,i)}),this.h.attachProtoVectorListener("handedness",(i,n)=>{var a=this.handedness,s=a.push,o=[];for(let u of i){i=Ws(u);let d=[];for(let h of i.h())d.push({score:$t(h,2)??0,index:Xt(h,1)??0??-1,categoryName:vt(je(h,3))??""??"",displayName:vt(je(h,4))??""??""});o.push(d)}s.call(a,...o),Q(this,n)}),this.h.attachEmptyPacketListener("handedness",i=>{Q(this,i)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};wt.prototype.detectForVideo=wt.prototype.I,wt.prototype.detect=wt.prototype.H,wt.prototype.setOptions=wt.prototype.A,wt.createFromModelPath=function(e,t){return Re(wt,e,{baseOptions:{modelAssetPath:t}})},wt.createFromModelBuffer=function(e,t){return Re(wt,e,{baseOptions:{modelAssetBuffer:t}})},wt.createFromOptions=function(e,t){return Re(wt,e,t)},wt.HAND_CONNECTIONS=Nl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$hand_landmarker$hand_landmarker.HandLandmarker.HAND_CONNECTIONS",wt.HAND_CONNECTIONS);var p0=sr([0,1],[1,2],[2,3],[3,7],[0,4],[4,5],[5,6],[6,8],[9,10],[11,12],[11,13],[13,15],[15,17],[15,19],[15,21],[17,19],[12,14],[14,16],[16,18],[16,20],[16,22],[18,20],[11,23],[12,24],[23,24],[23,25],[24,26],[25,27],[26,28],[27,29],[28,30],[29,31],[30,32],[27,31],[28,32]);function Xf(e){e.i={faceLandmarks:[],faceBlendshapes:[],poseLandmarks:[],poseWorldLandmarks:[],poseSegmentationMasks:[],leftHandLandmarks:[],leftHandWorldLandmarks:[],rightHandLandmarks:[],rightHandWorldLandmarks:[]}}function Yf(e){try{if(!e.G)return e.i;e.G(e.i)}finally{Hs(e)}}function Ja(e,t){e=ma(e),t.push(ga(e))}var $e=class extends Mt{constructor(e,t){super(new or(e,t),"input_frames_image",null,!1),this.i={faceLandmarks:[],faceBlendshapes:[],poseLandmarks:[],poseWorldLandmarks:[],poseSegmentationMasks:[],leftHandLandmarks:[],leftHandWorldLandmarks:[],rightHandLandmarks:[],rightHandWorldLandmarks:[]},this.outputPoseSegmentationMasks=this.outputFaceBlendshapes=!1,se(e=this.m=new F1,0,1,t=new Qe),this.Z=new _l,se(this.m,0,2,this.Z),this.Aa=new jx,se(this.m,0,3,this.Aa),this.v=new qs,se(this.m,0,4,this.v),this.P=new R1,se(this.m,0,5,this.P),this.C=new P1,se(this.m,0,6,this.C),this.aa=new U1,se(this.m,0,7,this.aa),ue(this.v,2,.5),ue(this.v,3,.3),ue(this.P,2,.5),ue(this.C,2,.5),ue(this.C,3,.3),ue(this.aa,2,.5),ue(this.Z,2,.5)}D(){return"HolisticLandmarker"}get baseOptions(){return Be(this.m,Qe,1)}set baseOptions(e){se(this.m,0,1,e)}A(e){return"minFaceDetectionConfidence"in e&&ue(this.v,2,e.minFaceDetectionConfidence??.5),"minFaceSuppressionThreshold"in e&&ue(this.v,3,e.minFaceSuppressionThreshold??.3),"minFacePresenceConfidence"in e&&ue(this.P,2,e.minFacePresenceConfidence??.5),"outputFaceBlendshapes"in e&&(this.outputFaceBlendshapes=!!e.outputFaceBlendshapes),"minPoseDetectionConfidence"in e&&ue(this.C,2,e.minPoseDetectionConfidence??.5),"minPoseSuppressionThreshold"in e&&ue(this.C,3,e.minPoseSuppressionThreshold??.3),"minPosePresenceConfidence"in e&&ue(this.aa,2,e.minPosePresenceConfidence??.5),"outputPoseSegmentationMasks"in e&&(this.outputPoseSegmentationMasks=!!e.outputPoseSegmentationMasks),"minHandLandmarksConfidence"in e&&ue(this.Z,2,e.minHandLandmarksConfidence??.5),this.l(e)}H(e,t,r){var i=typeof t!="function"?t:{};return this.G=typeof t=="function"?t:r,Xf(this),ur(this,e,i),Yf(this)}I(e,t,r,i){var n=typeof r!="function"?r:{};return this.G=typeof r=="function"?r:i,Xf(this),Cr(this,e,n,t),Yf(this)}u(){var e=new Lt;Ze(e,"input_frames_image"),Ne(e,"pose_landmarks"),Ne(e,"pose_world_landmarks"),Ne(e,"face_landmarks"),Ne(e,"left_hand_landmarks"),Ne(e,"left_hand_world_landmarks"),Ne(e,"right_hand_landmarks"),Ne(e,"right_hand_world_landmarks");var t=new Dt,r=new of;Nt(r,1,"type.googleapis.com/mediapipe.tasks.vision.holistic_landmarker.proto.HolisticLandmarkerGraphOptions"),(function(n,a){if(a!=null)if(Array.isArray(a))ge(n,2,Rs(a,0,ra));else{if(!(typeof a=="string"||a instanceof xr||Du(a)))throw Error("invalid value in Any.value field: "+a+" expected a ByteString, a base64 encoded string, a Uint8Array or a jspb array");la(n,2,Is(a,!1),Ri())}})(r,this.m.h());var i=new Rt;Nt(i,2,"mediapipe.tasks.vision.holistic_landmarker.HolisticLandmarkerGraph"),ia(i,8,of,r),He(i,"IMAGE:input_frames_image"),Ie(i,"POSE_LANDMARKS:pose_landmarks"),Ie(i,"POSE_WORLD_LANDMARKS:pose_world_landmarks"),Ie(i,"FACE_LANDMARKS:face_landmarks"),Ie(i,"LEFT_HAND_LANDMARKS:left_hand_landmarks"),Ie(i,"LEFT_HAND_WORLD_LANDMARKS:left_hand_world_landmarks"),Ie(i,"RIGHT_HAND_LANDMARKS:right_hand_landmarks"),Ie(i,"RIGHT_HAND_WORLD_LANDMARKS:right_hand_world_landmarks"),i.A(t),Zt(e,i),js(this,e),this.h.attachProtoListener("pose_landmarks",(n,a)=>{Ja(n,this.i.poseLandmarks),Q(this,a)}),this.h.attachEmptyPacketListener("pose_landmarks",n=>{Q(this,n)}),this.h.attachProtoListener("pose_world_landmarks",(n,a)=>{var s=this.i.poseWorldLandmarks;n=dn(n),s.push(cn(n)),Q(this,a)}),this.h.attachEmptyPacketListener("pose_world_landmarks",n=>{Q(this,n)}),this.outputPoseSegmentationMasks&&(Ie(i,"POSE_SEGMENTATION_MASK:pose_segmentation_mask"),vn(this,"pose_segmentation_mask"),this.h.ha("pose_segmentation_mask",(n,a)=>{this.i.poseSegmentationMasks=[xn(this,n,!0,!this.G)],Q(this,a)}),this.h.attachEmptyPacketListener("pose_segmentation_mask",n=>{this.i.poseSegmentationMasks=[],Q(this,n)})),this.h.attachProtoListener("face_landmarks",(n,a)=>{Ja(n,this.i.faceLandmarks),Q(this,a)}),this.h.attachEmptyPacketListener("face_landmarks",n=>{Q(this,n)}),this.outputFaceBlendshapes&&(Ne(e,"extra_blendshapes"),Ie(i,"FACE_BLENDSHAPES:extra_blendshapes"),this.h.attachProtoListener("extra_blendshapes",(n,a)=>{var s=this.i.faceBlendshapes;this.outputFaceBlendshapes&&(n=Ws(n),s.push(xl(n.h()??[]))),Q(this,a)}),this.h.attachEmptyPacketListener("extra_blendshapes",n=>{Q(this,n)})),this.h.attachProtoListener("left_hand_landmarks",(n,a)=>{Ja(n,this.i.leftHandLandmarks),Q(this,a)}),this.h.attachEmptyPacketListener("left_hand_landmarks",n=>{Q(this,n)}),this.h.attachProtoListener("left_hand_world_landmarks",(n,a)=>{var s=this.i.leftHandWorldLandmarks;n=dn(n),s.push(cn(n)),Q(this,a)}),this.h.attachEmptyPacketListener("left_hand_world_landmarks",n=>{Q(this,n)}),this.h.attachProtoListener("right_hand_landmarks",(n,a)=>{Ja(n,this.i.rightHandLandmarks),Q(this,a)}),this.h.attachEmptyPacketListener("right_hand_landmarks",n=>{Q(this,n)}),this.h.attachProtoListener("right_hand_world_landmarks",(n,a)=>{var s=this.i.rightHandWorldLandmarks;n=dn(n),s.push(cn(n)),Q(this,a)}),this.h.attachEmptyPacketListener("right_hand_world_landmarks",n=>{Q(this,n)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};$e.prototype.detectForVideo=$e.prototype.I,$e.prototype.detect=$e.prototype.H,$e.prototype.setOptions=$e.prototype.A,$e.createFromModelPath=function(e,t){return Re($e,e,{baseOptions:{modelAssetPath:t}})},$e.createFromModelBuffer=function(e,t){return Re($e,e,{baseOptions:{modelAssetBuffer:t}})},$e.createFromOptions=function(e,t){return Re($e,e,t)},$e.HAND_CONNECTIONS=Nl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.HAND_CONNECTIONS",$e.HAND_CONNECTIONS),$e.POSE_CONNECTIONS=p0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.POSE_CONNECTIONS",$e.POSE_CONNECTIONS),$e.FACE_LANDMARKS_LIPS=Al,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_LIPS",$e.FACE_LANDMARKS_LIPS),$e.FACE_LANDMARKS_LEFT_EYE=Cl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_LEFT_EYE",$e.FACE_LANDMARKS_LEFT_EYE),$e.FACE_LANDMARKS_LEFT_EYEBROW=Ol,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_LEFT_EYEBROW",$e.FACE_LANDMARKS_LEFT_EYEBROW),$e.FACE_LANDMARKS_LEFT_IRIS=l0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_LEFT_IRIS",$e.FACE_LANDMARKS_LEFT_IRIS),$e.FACE_LANDMARKS_RIGHT_EYE=Rl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_RIGHT_EYE",$e.FACE_LANDMARKS_RIGHT_EYE),$e.FACE_LANDMARKS_RIGHT_EYEBROW=zl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_RIGHT_EYEBROW",$e.FACE_LANDMARKS_RIGHT_EYEBROW),$e.FACE_LANDMARKS_RIGHT_IRIS=d0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_RIGHT_IRIS",$e.FACE_LANDMARKS_RIGHT_IRIS),$e.FACE_LANDMARKS_FACE_OVAL=Bl,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_FACE_OVAL",$e.FACE_LANDMARKS_FACE_OVAL),$e.FACE_LANDMARKS_CONTOURS=c0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_CONTOURS",$e.FACE_LANDMARKS_CONTOURS),$e.FACE_LANDMARKS_TESSELATION=h0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$holistic_landmarker$holistic_landmarker.HolisticLandmarker.FACE_LANDMARKS_TESSELATION",$e.FACE_LANDMARKS_TESSELATION);var Ht=class extends Mt{constructor(e,t){super(new or(e,t),"input_image","norm_rect",!0),this.m={classifications:[]},se(e=this.i=new G1,0,1,t=new Qe)}D(){return"ImageClassifier"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){return se(this.i,0,2,Eu(e,Be(this.i,gl,2))),this.l(e)}Ga(e,t){return this.m={classifications:[]},ur(this,e,t),this.m}Ha(e,t,r){return this.m={classifications:[]},Cr(this,e,r,t),this.m}u(){var e=new Lt;Ze(e,"input_image"),Ze(e,"norm_rect"),Ne(e,"classifications");var t=new Dt;Ir(t,Hx,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.image_classifier.ImageClassifierGraph"),He(r,"IMAGE:input_image"),He(r,"NORM_RECT:norm_rect"),Ie(r,"CLASSIFICATIONS:classifications"),r.A(t),Zt(e,r),this.h.attachProtoListener("classifications",(i,n)=>{this.m=iE(zx(i)),Q(this,n)}),this.h.attachEmptyPacketListener("classifications",i=>{Q(this,i)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};Ht.prototype.classifyForVideo=Ht.prototype.Ha,Ht.prototype.classify=Ht.prototype.Ga,Ht.prototype.setOptions=Ht.prototype.A,Ht.createFromModelPath=function(e,t){return Re(Ht,e,{baseOptions:{modelAssetPath:t}})},Ht.createFromModelBuffer=function(e,t){return Re(Ht,e,{baseOptions:{modelAssetBuffer:t}})},Ht.createFromOptions=function(e,t){return Re(Ht,e,t)};var zt=class extends Mt{constructor(e,t){super(new or(e,t),"image_in","norm_rect",!0),this.i=new V1,this.embeddings={embeddings:[]},se(e=this.i,0,1,t=new Qe)}D(){return"ImageEmbedder"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){var t=this.i,r=Be(this.i,mf,2);if(r=r?r.clone():new mf,e.l2Normalize!==void 0){var i=e.l2Normalize;ge(r,1,i==null?i:ds(i))}else"l2Normalize"in e&&ge(r,1);return e.quantize!==void 0?ge(r,2,(i=e.quantize)==null?i:ds(i)):"quantize"in e&&ge(r,2),se(t,0,2,r),this.l(e)}Na(e,t){return ur(this,e,t),this.embeddings}Oa(e,t,r){return Cr(this,e,r,t),this.embeddings}u(){var e=new Lt;Ze(e,"image_in"),Ze(e,"norm_rect"),Ne(e,"embeddings_out");var t=new Dt;Ir(t,Kx,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.image_embedder.ImageEmbedderGraph"),He(r,"IMAGE:image_in"),He(r,"NORM_RECT:norm_rect"),Ie(r,"EMBEDDINGS:embeddings_out"),r.A(t),Zt(e,r),this.h.attachProtoListener("embeddings_out",(i,n)=>{i=Dx(i),this.embeddings=(function(a){return{embeddings:Li(a,Mx,1).map(s=>{var o={headIndex:Xt(s,3)??0??-1,headName:vt(je(s,4))??""??""};if(Am(s,1,ns))s=Ti(s=gu(s,Bx,1,ns),1,Bt),o.floatEmbedding=s.slice();else{let u=new Uint8Array(0);o.quantizedEmbedding=gu(s,Nx,2,ns)?.h()?.i()??u}return o}),timestampMs:Y1(je(a,2,void 0,hs)??Sm)}})(i),Q(this,n)}),this.h.attachEmptyPacketListener("embeddings_out",i=>{Q(this,i)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};zt.cosineSimilarity=function(e,t){if(e.floatEmbedding&&t.floatEmbedding)e=vf(e.floatEmbedding,t.floatEmbedding);else{if(!e.quantizedEmbedding||!t.quantizedEmbedding)throw Error("Cannot compute cosine similarity between quantized and float embeddings.");e=vf(wf(e.quantizedEmbedding),wf(t.quantizedEmbedding))}return e},zt.prototype.embedForVideo=zt.prototype.Oa,zt.prototype.embed=zt.prototype.Na,zt.prototype.setOptions=zt.prototype.A,zt.createFromModelPath=function(e,t){return Re(zt,e,{baseOptions:{modelAssetPath:t}})},zt.createFromModelBuffer=function(e,t){return Re(zt,e,{baseOptions:{modelAssetBuffer:t}})},zt.createFromOptions=function(e,t){return Re(zt,e,t)};var Bu=class{constructor(e,t,r){this.confidenceMasks=e,this.categoryMask=t,this.qualityScores=r}close(){this.confidenceMasks?.forEach(e=>{e.close()}),this.categoryMask?.close()}};function bE(e){var t=(function(r){return Li(r,Rt,1)})(e.ka()).filter(r=>(vt(je(r,1))??"").includes("mediapipe.tasks.TensorsToSegmentationCalculator"));if(e.v=[],t.length>1)throw Error("The graph has more than one mediapipe.tasks.TensorsToSegmentationCalculator.");t.length===1&&(Be(t[0],Dt,7)?.u()?.h()??new Map).forEach((r,i)=>{e.v[Number(i)]=vt(je(r,1))??""})}function Zf(e){e.categoryMask=void 0,e.confidenceMasks=void 0,e.qualityScores=void 0}function Qf(e){try{let t=new Bu(e.confidenceMasks,e.categoryMask,e.qualityScores);if(!e.m)return t;e.m(t)}finally{Hs(e)}}Bu.prototype.close=Bu.prototype.close;var At=class extends Mt{constructor(e,t){super(new or(e,t),"image_in","norm_rect",!1),this.v=[],this.outputCategoryMask=!1,this.outputConfidenceMasks=!0,this.i=new $l,this.C=new W1,se(this.i,0,3,this.C),se(e=this.i,0,1,t=new Qe)}D(){return"ImageSegmenter"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){return e.displayNamesLocale!==void 0?ge(this.i,2,Pr(e.displayNamesLocale)):"displayNamesLocale"in e&&ge(this.i,2),"outputCategoryMask"in e&&(this.outputCategoryMask=e.outputCategoryMask??!1),"outputConfidenceMasks"in e&&(this.outputConfidenceMasks=e.outputConfidenceMasks??!0),super.l(e)}M(){bE(this)}segment(e,t,r){var i=typeof t!="function"?t:{};return this.m=typeof t=="function"?t:r,Zf(this),ur(this,e,i),Qf(this)}cb(e,t,r,i){var n=typeof r!="function"?r:{};return this.m=typeof r=="function"?r:i,Zf(this),Cr(this,e,n,t),Qf(this)}Ra(){return this.v}u(){var e=new Lt;Ze(e,"image_in"),Ze(e,"norm_rect");var t=new Dt;Ir(t,j1,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.image_segmenter.ImageSegmenterGraph"),He(r,"IMAGE:image_in"),He(r,"NORM_RECT:norm_rect"),r.A(t),Zt(e,r),js(this,e),this.outputConfidenceMasks&&(Ne(e,"confidence_masks"),Ie(r,"CONFIDENCE_MASKS:confidence_masks"),vn(this,"confidence_masks"),this.h.ia("confidence_masks",(i,n)=>{this.confidenceMasks=i.map(a=>xn(this,a,!0,!this.m)),Q(this,n)}),this.h.attachEmptyPacketListener("confidence_masks",i=>{this.confidenceMasks=[],Q(this,i)})),this.outputCategoryMask&&(Ne(e,"category_mask"),Ie(r,"CATEGORY_MASK:category_mask"),vn(this,"category_mask"),this.h.ha("category_mask",(i,n)=>{this.categoryMask=xn(this,i,!1,!this.m),Q(this,n)}),this.h.attachEmptyPacketListener("category_mask",i=>{this.categoryMask=void 0,Q(this,i)})),Ne(e,"quality_scores"),Ie(r,"QUALITY_SCORES:quality_scores"),this.h.attachFloatVectorListener("quality_scores",(i,n)=>{this.qualityScores=i,Q(this,n)}),this.h.attachEmptyPacketListener("quality_scores",i=>{this.categoryMask=void 0,Q(this,i)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};At.prototype.getLabels=At.prototype.Ra,At.prototype.segmentForVideo=At.prototype.cb,At.prototype.segment=At.prototype.segment,At.prototype.setOptions=At.prototype.A,At.createFromModelPath=function(e,t){return Re(At,e,{baseOptions:{modelAssetPath:t}})},At.createFromModelBuffer=function(e,t){return Re(At,e,{baseOptions:{modelAssetBuffer:t}})},At.createFromOptions=function(e,t){return Re(At,e,t)};var $E={0:0,1:1,2:2,3:3};function ou(){return El()?void 0:document.createElement("canvas")}var Ct=class extends Ts{constructor(e,t){super(new mE(e,t)),this.v=new Ui,this.delegate="CPU",this.i=0,this.baseOptions=new Qe,this.C=this.m=0}D(){return"InteractiveSegmenter"}get j(){return this.h.j}A(e){return this.delegate=e.baseOptions?.delegate??"CPU",super.l(e)}eb(e){if(this.i===0)throw Error("Segmenter is not initialized.");var t;if(this.m!==0&&(this.j._free(this.m),this.m=0),!(t=typeof ImageData<"u"&&e instanceof ImageData))if(typeof e!="object"||e===null)t=!1;else{t=e.data;var r=e.width,i=e.height;t=Number.isInteger(r)&&r>0&&Number.isInteger(i)&&i>0&&(t instanceof Uint8ClampedArray||t instanceof Uint8Array)}if(t)t=e.width,r=e.height,e=e.data;else{if([t,r]=kl(e),typeof OffscreenCanvas<"u")i=new OffscreenCanvas(t,r);else{if(typeof document>"u")throw Error("Canvas is not supported in this environment.");i=document.createElement("canvas")}if(i.width=t,i.height=r,!(i=i.getContext("2d")))throw Error("Canvas 2D context is not supported in this environment.");i.drawImage(e,0,0),e=i.getImageData(0,0,t,r).data}if(!e)throw Error("Unsupported image source or failed to extract image pixels.");i=(function({Wa:a,width:s,height:o}){if(s<=0||o<=0)throw Error(`Invalid image dimensions: ${s}x${o}. Dimensions must be positive.`);if(a%(s*o)!==0)throw Error(`Invalid image dimensions or pixel data length. Pixel data length ${a} is not a multiple of the number of pixels (${s*o}).`);if((a/=s*o)!==4&&a!==3&&a!==1)throw Error(`Invalid image dimensions or pixel data length. Calculated channels: ${a}. Expected 1, 3, or 4.`);return a})({Wa:e.length,width:t,height:r});var n=this.j._malloc(e.length);if(this.j.HEAPU8.set(e,n),this.m=n,!this.j._interactive_segmenter_set_image(this.i,n,t,r,i))throw Error("Failed to set image on native engine.")}segment(e){if(this.i===0)throw Error("Segmenter is not initialized.");var t=(function(d){d=d.map(({isCompleted:p,brushMode:f,point:g})=>{f=$E[f]??0,g=g.map(({x:b,y:E})=>{var v=new Yx;return un(v,1,b),un(v,2,E),v});var y=new Zx;return yu(y,p),la(y,1,Fr(f),0),mu(y,2,g),y});var h=new Qx;return mu(h,1,d),Jx(h)})(e);e=this.j._malloc(t.length),this.j.HEAPU8.set(t,e);var r=this.j._malloc(12),i=r+4,n=r+8,a=0,s=this.C++;try{if(this.o)if(this.delegate==="GPU"){var o=this.o;++o.h.U,o.i.set(s,performance.now())}else{var u=this.o;++u.h.R,u.i.set(s,performance.now())}if((a=this.j._interactive_segmenter_segment(this.i,e,t.length,r,i,n))===0)throw Error("Segmentation failed.");this.o?.za(s);let d=this.j.HEAPU32[r/4],h=this.j.HEAPU32[i/4],p=new Float32Array(this.j.HEAPU8.buffer,a,this.j.HEAPU32[n/4]/4),f=new Float32Array(p);if(o=d*h,(f instanceof Uint8Array||f instanceof Float32Array)&&f.length!==o)throw Error("Unsupported channel count: "+f.length/o);return new st([f],!0,!1,this.h.j.canvas??void 0,this.v,d,h)}finally{e!==0&&this.j._free(e),r!==0&&this.j._free(r),a!==0&&this.j._free(a)}}u(){this.i!==0&&(this.o?.xa(),this.j._interactive_segmenter_close(this.i),this.i=0),this.m!==0&&(this.j._free(this.m),this.m=0);var e=new $s;if(this.delegate==="GPU"){var t=new _1;ir(e,2,Ur,t)}else Tr(t=new xx,1,4),ir(e,1,Ur,t);if(se(this.baseOptions,0,3,e),e=Px(this.baseOptions),t=this.j._malloc(e.length),this.j.HEAPU8.set(e,t),this.i=this.j._interactive_segmenter_create(t,e.length),this.j._free(t),this.i===0)throw Error("Failed to create native InteractiveSegmenter engine.");this.o?.ya()}close(){this.i!==0&&(this.j._interactive_segmenter_close(this.i),this.i=0),this.m!==0&&(this.j._free(this.m),this.m=0),this.v.close(),super.close()}};Ct.prototype.close=Ct.prototype.close,Ct.prototype.segment=Ct.prototype.segment,Ct.prototype.setImage=Ct.prototype.eb,Ct.prototype.setOptions=Ct.prototype.A,Ct.createFromModelPath=function(e,t){return as(Ct,ou(),e,{baseOptions:{modelAssetPath:t}})},Ct.createFromModelBuffer=function(e,t){return as(Ct,ou(),e,{baseOptions:{modelAssetBuffer:t}})},Ct.createFromOptions=function(e,t){var r=t.canvas??ou();return as(Ct,r,e,t)};var Nu=class{constructor(e,t,r){this.confidenceMasks=e,this.categoryMask=t,this.qualityScores=r}close(){this.confidenceMasks?.forEach(e=>{e.close()}),this.categoryMask?.close()}};Nu.prototype.close=Nu.prototype.close;var vr=class extends Mt{constructor(e,t){super(new or(e,t),"image_in","norm_rect_in",!1),this.outputCategoryMask=!1,this.outputConfidenceMasks=!0,this.i=new $l,this.v=new W1,se(this.i,0,3,this.v),se(e=this.i,0,1,t=new Qe)}D(){return"InteractiveSegmenterLegacy"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){return"outputCategoryMask"in e&&(this.outputCategoryMask=e.outputCategoryMask??!1),"outputConfidenceMasks"in e&&(this.outputConfidenceMasks=e.outputConfidenceMasks??!0),super.l(e)}segment(e,t,r,i){var n=typeof r!="function"?r:{};if(this.m=typeof r=="function"?r:i,this.qualityScores=this.categoryMask=this.confidenceMasks=void 0,r=this.J+1,i=new H1,t.keypoint&&t.scribble)throw Error("Cannot provide both keypoint and scribble.");if(t.keypoint){var a=new nu;yu(a,!0),un(a,1,t.keypoint.x),un(a,2,t.keypoint.y),ir(i,1,xu,a)}else{if(!t.scribble)throw Error("Must provide either a keypoint or a scribble.");{let o=new eE;for(a of t.scribble)yu(t=new nu,!0),un(t,1,a.x),un(t,2,a.y),ia(o,1,nu,t);ir(i,2,xu,o)}}this.h.addProtoToStream(i.h(),"mediapipe.tasks.vision.interactive_segmenter_legacy.proto.RegionOfInterest","roi_in",r),ur(this,e,n);e:{try{let o=new Nu(this.confidenceMasks,this.categoryMask,this.qualityScores);if(!this.m){var s=o;break e}this.m(o)}finally{Hs(this)}s=void 0}return s}u(){var e=new Lt;Ze(e,"image_in"),Ze(e,"roi_in"),Ze(e,"norm_rect_in");var t=new Dt;Ir(t,j1,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.interactive_segmenter_legacy.InteractiveSegmenterLegacyGraph"),He(r,"IMAGE:image_in"),He(r,"ROI:roi_in"),He(r,"NORM_RECT:norm_rect_in"),r.A(t),Zt(e,r),js(this,e),this.outputConfidenceMasks&&(Ne(e,"confidence_masks"),Ie(r,"CONFIDENCE_MASKS:confidence_masks"),vn(this,"confidence_masks"),this.h.ia("confidence_masks",(i,n)=>{this.confidenceMasks=i.map(a=>xn(this,a,!0,!this.m)),Q(this,n)}),this.h.attachEmptyPacketListener("confidence_masks",i=>{this.confidenceMasks=[],Q(this,i)})),this.outputCategoryMask&&(Ne(e,"category_mask"),Ie(r,"CATEGORY_MASK:category_mask"),vn(this,"category_mask"),this.h.ha("category_mask",(i,n)=>{this.categoryMask=xn(this,i,!1,!this.m),Q(this,n)}),this.h.attachEmptyPacketListener("category_mask",i=>{this.categoryMask=void 0,Q(this,i)})),Ne(e,"quality_scores"),Ie(r,"QUALITY_SCORES:quality_scores"),this.h.attachFloatVectorListener("quality_scores",(i,n)=>{this.qualityScores=i,Q(this,n)}),this.h.attachEmptyPacketListener("quality_scores",i=>{this.categoryMask=void 0,Q(this,i)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};vr.prototype.segment=vr.prototype.segment,vr.prototype.setOptions=vr.prototype.A,vr.createFromModelPath=function(e,t){return Re(vr,e,{baseOptions:{modelAssetPath:t}})},vr.createFromModelBuffer=function(e,t){return Re(vr,e,{baseOptions:{modelAssetBuffer:t}})},vr.createFromOptions=function(e,t){return Re(vr,e,t)};var Kt=class extends Mt{constructor(e,t){super(new or(e,t),"input_frame_gpu","norm_rect",!1),this.m={detections:[]},se(e=this.i=new K1,0,1,t=new Qe)}D(){return"ObjectDetector"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){return e.displayNamesLocale!==void 0?ge(this.i,2,Pr(e.displayNamesLocale)):"displayNamesLocale"in e&&ge(this.i,2),e.maxResults!==void 0?Tr(this.i,3,e.maxResults):"maxResults"in e&&ge(this.i,3),e.scoreThreshold!==void 0?ue(this.i,4,e.scoreThreshold):"scoreThreshold"in e&&ge(this.i,4),e.categoryAllowlist!==void 0?fs(this.i,5,e.categoryAllowlist):"categoryAllowlist"in e&&ge(this.i,5),e.categoryDenylist!==void 0?fs(this.i,6,e.categoryDenylist):"categoryDenylist"in e&&ge(this.i,6),this.l(e)}H(e,t){return this.m={detections:[]},ur(this,e,t),this.m}I(e,t,r){return this.m={detections:[]},Cr(this,e,r,t),this.m}u(){var e=new Lt;Ze(e,"input_frame_gpu"),Ze(e,"norm_rect"),Ne(e,"detections");var t=new Dt;Ir(t,tE,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.ObjectDetectorGraph"),He(r,"IMAGE:input_frame_gpu"),He(r,"NORM_RECT:norm_rect"),Ie(r,"DETECTIONS:detections"),r.A(t),Zt(e,r),this.h.attachProtoVectorListener("detections",(i,n)=>{for(let a of i)i=I1(a),this.m.detections.push(Z1(i));Q(this,n)}),this.h.attachEmptyPacketListener("detections",i=>{Q(this,i)}),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};Kt.prototype.detectForVideo=Kt.prototype.I,Kt.prototype.detect=Kt.prototype.H,Kt.prototype.setOptions=Kt.prototype.A,Kt.createFromModelPath=async function(e,t){return Re(Kt,e,{baseOptions:{modelAssetPath:t}})},Kt.createFromModelBuffer=function(e,t){return Re(Kt,e,{baseOptions:{modelAssetBuffer:t}})},Kt.createFromOptions=function(e,t){return Re(Kt,e,t)};var Mu=class{constructor(e,t,r){this.landmarks=e,this.worldLandmarks=t,this.segmentationMasks=r}close(){this.segmentationMasks?.forEach(e=>{e.close()})}};function Jf(e){e.landmarks=[],e.worldLandmarks=[],e.segmentationMasks=void 0}function em(e){try{let t=new Mu(e.landmarks,e.worldLandmarks,e.segmentationMasks);if(!e.v)return t;e.v(t)}finally{Hs(e)}}Mu.prototype.close=Mu.prototype.close;var Ot=class extends Mt{constructor(e,t){super(new or(e,t),"image_in","norm_rect",!1),this.landmarks=[],this.worldLandmarks=[],this.outputSegmentationMasks=!1,se(e=this.i=new X1,0,1,t=new Qe),this.C=new U1,se(this.i,0,3,this.C),this.m=new P1,se(this.i,0,2,this.m),Tr(this.m,4,1),ue(this.m,2,.5),ue(this.C,2,.5),ue(this.i,4,.5)}D(){return"PoseLandmarker"}get baseOptions(){return Be(this.i,Qe,1)}set baseOptions(e){se(this.i,0,1,e)}A(e){return"numPoses"in e&&Tr(this.m,4,e.numPoses??1),"minPoseDetectionConfidence"in e&&ue(this.m,2,e.minPoseDetectionConfidence??.5),"minTrackingConfidence"in e&&ue(this.i,4,e.minTrackingConfidence??.5),"minPosePresenceConfidence"in e&&ue(this.C,2,e.minPosePresenceConfidence??.5),"outputSegmentationMasks"in e&&(this.outputSegmentationMasks=e.outputSegmentationMasks??!1),this.l(e)}H(e,t,r){var i=typeof t!="function"?t:{};return this.v=typeof t=="function"?t:r,Jf(this),ur(this,e,i),em(this)}I(e,t,r,i){var n=typeof r!="function"?r:{};return this.v=typeof r=="function"?r:i,Jf(this),Cr(this,e,n,t),em(this)}u(){var e=new Lt;Ze(e,"image_in"),Ze(e,"norm_rect"),Ne(e,"normalized_landmarks"),Ne(e,"world_landmarks"),Ne(e,"segmentation_masks");var t=new Dt;Ir(t,rE,this.i);var r=new Rt;Nt(r,2,"mediapipe.tasks.vision.pose_landmarker.PoseLandmarkerGraph"),He(r,"IMAGE:image_in"),He(r,"NORM_RECT:norm_rect"),Ie(r,"NORM_LANDMARKS:normalized_landmarks"),Ie(r,"WORLD_LANDMARKS:world_landmarks"),r.A(t),Zt(e,r),js(this,e),this.h.attachProtoVectorListener("normalized_landmarks",(i,n)=>{this.landmarks=[];for(let a of i)i=ma(a),this.landmarks.push(ga(i));Q(this,n)}),this.h.attachEmptyPacketListener("normalized_landmarks",i=>{this.landmarks=[],Q(this,i)}),this.h.attachProtoVectorListener("world_landmarks",(i,n)=>{this.worldLandmarks=[];for(let a of i)i=dn(a),this.worldLandmarks.push(cn(i));Q(this,n)}),this.h.attachEmptyPacketListener("world_landmarks",i=>{this.worldLandmarks=[],Q(this,i)}),this.outputSegmentationMasks&&(Ie(r,"SEGMENTATION_MASK:segmentation_masks"),vn(this,"segmentation_masks"),this.h.ia("segmentation_masks",(i,n)=>{this.segmentationMasks=i.map(a=>xn(this,a,!0,!this.v)),Q(this,n)}),this.h.attachEmptyPacketListener("segmentation_masks",i=>{this.segmentationMasks=[],Q(this,i)})),e=e.h(),this.setGraph(new Uint8Array(e),!0)}};Ot.prototype.detectForVideo=Ot.prototype.I,Ot.prototype.detect=Ot.prototype.H,Ot.prototype.setOptions=Ot.prototype.A,Ot.createFromModelPath=function(e,t){return Re(Ot,e,{baseOptions:{modelAssetPath:t}})},Ot.createFromModelBuffer=function(e,t){return Re(Ot,e,{baseOptions:{modelAssetBuffer:t}})},Ot.createFromOptions=function(e,t){return Re(Ot,e,t)},Ot.POSE_CONNECTIONS=p0,qe("module$exports$google3$third_party$mediapipe$tasks$web$vision$pose_landmarker$pose_landmarker.PoseLandmarker.POSE_CONNECTIONS",Ot.POSE_CONNECTIONS);var mr={};var ec=Object.defineProperty,xE=Object.getOwnPropertyDescriptor,EE=Object.getOwnPropertyNames,kE=Object.prototype.hasOwnProperty,TE=(e=>typeof $i<"u"?$i:typeof Proxy<"u"?new Proxy(e,{get:(t,r)=>(typeof $i<"u"?$i:t)[r]}):e)(function(e){if(typeof $i<"u")return $i.apply(this,arguments);throw Error('Dynamic require of "'+e+'" is not supported')}),M=(e,t,r)=>()=>{if(r)throw r[0];try{return e&&(t=e(e=0)),t}catch(i){throw r=[i],i}},Pn=(e,t)=>{for(var r in t)ec(e,r,{get:t[r],enumerable:!0})},SE=(e,t,r,i)=>{if(t&&typeof t=="object"||typeof t=="function")for(let n of EE(t))!kE.call(e,n)&&n!==r&&ec(e,n,{get:()=>t[n],enumerable:!(i=xE(t,n))||i.enumerable});return e},za=e=>SE(ec({},"__esModule",{value:!0}),e),zn,Kr,Ml,Nn,Dl,Qy,Jy,tc=M(()=>{"use strict";zn=new Map,Kr=[],Ml=new WeakMap,Nn=(e,t,r)=>{if(t&&typeof t.init=="function"&&typeof t.createInferenceSessionHandler=="function"){let i=zn.get(e);if(i===void 0)zn.set(e,{backend:t,priority:r});else{if(i.priority>r)return;if(i.priority===r&&i.backend!==t)throw new Error(`cannot register backend "${e}" using priority ${r}`)}if(r>=0){let n=Kr.indexOf(e);n!==-1&&Kr.splice(n,1);for(let a=0;a<Kr.length;a++)if(zn.get(Kr[a]).priority<=r){Kr.splice(a,0,e);return}Kr.push(e)}return}throw new TypeError("not a valid backend")},Dl=async e=>{let t=zn.get(e);if(!t)return"backend not found.";if(t.initialized)return t.backend;if(t.aborted)return t.error;{let r=!!t.initPromise;try{if(!r){let i=t.backend,n=Ml.get(i);t.initPromise=n?n.then(async()=>i.init(e),async()=>i.init(e)):i.init(e),Ml.set(i,t.initPromise)}return await t.initPromise,t.initialized=!0,t.backend}catch(i){return r||(t.error=`${i}`,t.aborted=!0),t.error}finally{delete t.initPromise}}},Qy=async e=>{let t=e.executionProviders||[],r=t.map(u=>typeof u=="string"?u:u.name),i=r.length===0?Kr:r,n,a=[],s=new Set;for(let u of i){let d=await Dl(u);typeof d=="string"?a.push({name:u,err:d}):(n||(n=d),n===d&&s.add(u))}if(!n)throw new Error(`no available backend found. ERR: ${a.map(u=>`[${u.name}] ${u.err}`).join(", ")}`);for(let{name:u,err:d}of a)r.includes(u)&&console.warn(`removing requested execution provider "${u}" from session options because it is not available: ${d}`);let o=t.filter(u=>s.has(typeof u=="string"?u:u.name));return[n,new Proxy(e,{get:(u,d)=>d==="executionProviders"?o:Reflect.get(u,d)})]},Jy=async()=>{let e=[];for(let r of Kr){if(typeof zn.get(r).backend.createLoraAdapterHandler!="function")continue;let i=await Dl(r);if(typeof i!="string")return i;e.push({name:r,err:i})}let t=e.length===0?"":` ERR: ${e.map(r=>`[${r.name}] ${r.err}`).join(", ")}`;throw new Error(`no available backend supports LoRA adapters.${t}`)}}),IE=M(()=>{"use strict";tc()}),e3,AE=M(()=>{"use strict";e3="1.31.1"}),Ll,mt,t3=M(()=>{"use strict";AE(),Ll="warning",mt={wasm:{},webgl:{},webgpu:{},versions:{common:e3},set logLevel(e){if(e!==void 0){if(typeof e!="string"||["verbose","info","warning","error","fatal"].indexOf(e)===-1)throw new Error(`Unsupported logging level: ${e}`);Ll=e}},get logLevel(){return Ll}},Object.defineProperty(mt,"logLevel",{enumerable:!0})}),Le,CE=M(()=>{"use strict";t3(),Le=mt}),po,Pl,er,Ft,Yi,Zi,rc=M(()=>{"use strict";t3(),po=(e,t)=>{(typeof mt.trace>"u"?!mt.wasm.trace:!mt.trace)||console.timeStamp(`${e}::ORT::${t}`)},Pl=(e,t)=>{let r=new Error().stack?.split(/\r\n|\r|\n/g)||[],i=!1;for(let n=0;n<r.length;n++){if(i&&!r[n].includes("TRACE_FUNC")){let a=`FUNC_${e}::${r[n].trim().split(" ")[1]}`;t&&(a+=`::${t}`),po("CPU",a);return}r[n].includes("TRACE_FUNC")&&(i=!0)}},er=e=>{(typeof mt.trace>"u"?!mt.wasm.trace:!mt.trace)||Pl("BEGIN",e)},Ft=e=>{(typeof mt.trace>"u"?!mt.wasm.trace:!mt.trace)||Pl("END",e)},Yi=e=>{(typeof mt.trace>"u"?!mt.wasm.trace:!mt.trace)||console.time(`ORT::${e}`)},Zi=e=>{(typeof mt.trace>"u"?!mt.wasm.trace:!mt.trace)||console.timeEnd(`ORT::${e}`)}}),ic,r3=M(()=>{"use strict";tc(),rc(),ic=class i3{constructor(t,r){this.backend=t,this.handler=r}static async create(t){if(er(),typeof t!="string"&&!(t instanceof Uint8Array))throw new TypeError("Unexpected argument[0]: must be 'path' or 'buffer'.");let r=await Jy(),i=await r.createLoraAdapterHandler(t);return Ft(),new i3(r,i)}async release(){return this.handler.dispose()}}}),n3,a3,OE=M(()=>{"use strict";n3=(e,t)=>{let r=typeof document<"u"?document.createElement("canvas"):new OffscreenCanvas(1,1);r.width=e.dims[3],r.height=e.dims[2];let i=r.getContext("2d");if(i!=null){let n,a;t?.tensorLayout!==void 0&&t.tensorLayout==="NHWC"?(n=e.dims[2],a=e.dims[3]):(n=e.dims[3],a=e.dims[2]);let s=t?.format!==void 0?t.format:"RGB",o=t?.norm,u,d;o===void 0||o.mean===void 0?u=[255,255,255,255]:typeof o.mean=="number"?u=[o.mean,o.mean,o.mean,o.mean]:(u=[o.mean[0],o.mean[1],o.mean[2],0],o.mean[3]!==void 0&&(u[3]=o.mean[3])),o===void 0||o.bias===void 0?d=[0,0,0,0]:typeof o.bias=="number"?d=[o.bias,o.bias,o.bias,o.bias]:(d=[o.bias[0],o.bias[1],o.bias[2],0],o.bias[3]!==void 0&&(d[3]=o.bias[3]));let h=a*n,p=0,f=h,g=h*2,y=-1;s==="RGBA"?(p=0,f=h,g=h*2,y=h*3):s==="RGB"?(p=0,f=h,g=h*2):s==="RBG"&&(p=0,g=h,f=h*2);for(let b=0;b<a;b++)for(let E=0;E<n;E++){let v=(e.data[p++]-d[0])*u[0],w=(e.data[f++]-d[1])*u[1],k=(e.data[g++]-d[2])*u[2],T=y===-1?255:(e.data[y++]-d[3])*u[3];i.fillStyle="rgba("+v+","+w+","+k+","+T+")",i.fillRect(E,b,1,1)}if("toDataURL"in r)return r.toDataURL();throw new Error("toDataURL is not supported")}else throw new Error("Can not access image data")},a3=(e,t)=>{let r=typeof document<"u"?document.createElement("canvas").getContext("2d"):new OffscreenCanvas(1,1).getContext("2d"),i;if(r!=null){let n,a,s;t?.tensorLayout!==void 0&&t.tensorLayout==="NHWC"?(n=e.dims[2],a=e.dims[1],s=e.dims[3]):(n=e.dims[3],a=e.dims[2],s=e.dims[1]);let o=t!==void 0&&t.format!==void 0?t.format:"RGB",u=t?.norm,d,h;u===void 0||u.mean===void 0?d=[255,255,255,255]:typeof u.mean=="number"?d=[u.mean,u.mean,u.mean,u.mean]:(d=[u.mean[0],u.mean[1],u.mean[2],255],u.mean[3]!==void 0&&(d[3]=u.mean[3])),u===void 0||u.bias===void 0?h=[0,0,0,0]:typeof u.bias=="number"?h=[u.bias,u.bias,u.bias,u.bias]:(h=[u.bias[0],u.bias[1],u.bias[2],0],u.bias[3]!==void 0&&(h[3]=u.bias[3]));let p=a*n;if(t!==void 0&&(t.format!==void 0&&s===4&&t.format!=="RGBA"||s===3&&t.format!=="RGB"&&t.format!=="BGR"))throw new Error("Tensor format doesn't match input tensor dims");let f=4,g=0,y=1,b=2,E=3,v=0,w=p,k=p*2,T=-1;o==="RGBA"?(v=0,w=p,k=p*2,T=p*3):o==="RGB"?(v=0,w=p,k=p*2):o==="RBG"&&(v=0,k=p,w=p*2),i=r.createImageData(n,a);for(let I=0;I<a*n;g+=f,y+=f,b+=f,E+=f,I++)i.data[g]=(e.data[v++]-h[0])*d[0],i.data[y]=(e.data[w++]-h[1])*d[1],i.data[b]=(e.data[k++]-h[2])*d[2],i.data[E]=T===-1?255:(e.data[T++]-h[3])*d[3]}else throw new Error("Can not access image data");return i}}),Ys,s3,o3,u3,l3,d3,RE=M(()=>{"use strict";nc(),Ys=(e,t)=>{if(e===void 0)throw new Error("Image buffer must be defined");if(t.height===void 0||t.width===void 0)throw new Error("Image height and width must be defined");if(t.tensorLayout==="NHWC")throw new Error("NHWC Tensor layout is not supported yet");let{height:r,width:i}=t,n=t.norm??{mean:255,bias:0},a,s;typeof n.mean=="number"?a=[n.mean,n.mean,n.mean,n.mean]:a=[n.mean[0],n.mean[1],n.mean[2],n.mean[3]??255],typeof n.bias=="number"?s=[n.bias,n.bias,n.bias,n.bias]:s=[n.bias[0],n.bias[1],n.bias[2],n.bias[3]??0];let o=t.format!==void 0?t.format:"RGBA",u=t.tensorFormat!==void 0&&t.tensorFormat!==void 0?t.tensorFormat:"RGB",d=r*i,h=u==="RGBA"?new Float32Array(d*4):new Float32Array(d*3),p=4,f=0,g=1,y=2,b=3,E=0,v=d,w=d*2,k=-1;o==="RGB"&&(p=3,f=0,g=1,y=2,b=-1),u==="RGBA"?k=d*3:u==="RBG"?(E=0,w=d,v=d*2):u==="BGR"&&(w=0,v=d,E=d*2);for(let T=0;T<d;T++,f+=p,y+=p,g+=p,b+=p)h[E++]=(e[f]+s[0])/a[0],h[v++]=(e[g]+s[1])/a[1],h[w++]=(e[y]+s[2])/a[2],k!==-1&&b!==-1&&(h[k++]=(e[b]+s[3])/a[3]);return u==="RGBA"?new Ut("float32",h,[1,4,r,i]):new Ut("float32",h,[1,3,r,i])},s3=async(e,t)=>{let r=typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement,i=typeof ImageData<"u"&&e instanceof ImageData,n=typeof ImageBitmap<"u"&&e instanceof ImageBitmap,a=typeof e=="string",s,o=t??{},u=()=>{if(typeof document<"u")return document.createElement("canvas");if(typeof OffscreenCanvas<"u")return new OffscreenCanvas(1,1);throw new Error("Canvas is not supported")},d=h=>typeof HTMLCanvasElement<"u"&&h instanceof HTMLCanvasElement||h instanceof OffscreenCanvas?h.getContext("2d"):null;if(r){let h=u();h.width=e.width,h.height=e.height;let p=d(h);if(p!=null){let f=e.height,g=e.width;if(t!==void 0&&t.resizedHeight!==void 0&&t.resizedWidth!==void 0&&(f=t.resizedHeight,g=t.resizedWidth),t!==void 0){if(o=t,t.tensorFormat!==void 0)throw new Error("Image input config format must be RGBA for HTMLImageElement");o.tensorFormat="RGBA",o.height=f,o.width=g}else o.tensorFormat="RGBA",o.height=f,o.width=g;p.drawImage(e,0,0),s=p.getImageData(0,0,g,f).data}else throw new Error("Can not access image data")}else if(i){let h,p;if(t!==void 0&&t.resizedWidth!==void 0&&t.resizedHeight!==void 0?(h=t.resizedHeight,p=t.resizedWidth):(h=e.height,p=e.width),t!==void 0&&(o=t),o.format="RGBA",o.height=h,o.width=p,t!==void 0){let f=u();f.width=p,f.height=h;let g=d(f);if(g!=null)g.putImageData(e,0,0),s=g.getImageData(0,0,p,h).data;else throw new Error("Can not access image data")}else s=e.data}else if(n){if(t===void 0)throw new Error("Please provide image config with format for Imagebitmap");let h=u();h.width=e.width,h.height=e.height;let p=d(h);if(p!=null){let f=e.height,g=e.width;return p.drawImage(e,0,0,g,f),s=p.getImageData(0,0,g,f).data,o.height=f,o.width=g,Ys(s,o)}else throw new Error("Can not access image data")}else{if(a)return new Promise((h,p)=>{let f=u(),g=d(f);if(!e||!g)return p();let y=new Image;y.crossOrigin="Anonymous",y.src=e,y.onload=()=>{f.width=y.width,f.height=y.height,g.drawImage(y,0,0,f.width,f.height);let b=g.getImageData(0,0,f.width,f.height);o.height=f.height,o.width=f.width,h(Ys(b.data,o))}});throw new Error("Input data provided is not supported - aborted tensor creation")}if(s!==void 0)return Ys(s,o);throw new Error("Input data provided is not supported - aborted tensor creation")},o3=(e,t)=>{let{width:r,height:i,download:n,dispose:a}=t,s=[1,i,r,4];return new Ut({location:"texture",type:"float32",texture:e,dims:s,download:n,dispose:a})},u3=(e,t)=>{let{dataType:r,dims:i,download:n,dispose:a}=t;return new Ut({location:"gpu-buffer",type:r??"float32",gpuBuffer:e,dims:i,download:n,dispose:a})},l3=(e,t)=>{let{dataType:r,dims:i,download:n,dispose:a}=t;return new Ut({location:"ml-tensor",type:r??"float32",mlTensor:e,dims:i,download:n,dispose:a})},d3=(e,t,r)=>new Ut({location:"cpu-pinned",type:e,data:t,dims:r??[t.length]})}),Hi,Aa,Ul,c3,zE=M(()=>{"use strict";Hi=new Map([["float32",Float32Array],["uint8",Uint8Array],["int8",Int8Array],["uint16",Uint16Array],["int16",Int16Array],["int32",Int32Array],["bool",Uint8Array],["float64",Float64Array],["uint32",Uint32Array],["int4",Uint8Array],["uint4",Uint8Array]]),Aa=new Map([[Float32Array,"float32"],[Uint8Array,"uint8"],[Int8Array,"int8"],[Uint16Array,"uint16"],[Int16Array,"int16"],[Int32Array,"int32"],[Float64Array,"float64"],[Uint32Array,"uint32"]]),Ul=!1,c3=()=>{if(!Ul){Ul=!0;let e=typeof BigInt64Array<"u"&&BigInt64Array.from,t=typeof BigUint64Array<"u"&&BigUint64Array.from,r=globalThis.Float16Array,i=typeof r<"u"&&r.from;e&&(Hi.set("int64",BigInt64Array),Aa.set(BigInt64Array,"int64")),t&&(Hi.set("uint64",BigUint64Array),Aa.set(BigUint64Array,"uint64")),i?(Hi.set("float16",r),Aa.set(r,"float16")):Hi.set("float16",Uint16Array)}}}),h3,p3,BE=M(()=>{"use strict";nc(),h3=e=>{let t=1;for(let r=0;r<e.length;r++){let i=e[r];if(typeof i!="number"||!Number.isSafeInteger(i))throw new TypeError(`dims[${r}] must be an integer, got: ${i}`);if(i<0)throw new RangeError(`dims[${r}] must be a non-negative integer, got: ${i}`);t*=i}return t},p3=(e,t)=>{switch(e.location){case"cpu":return new Ut(e.type,e.data,t);case"cpu-pinned":return new Ut({location:"cpu-pinned",data:e.data,type:e.type,dims:t});case"texture":return new Ut({location:"texture",texture:e.texture,type:e.type,dims:t});case"gpu-buffer":return new Ut({location:"gpu-buffer",gpuBuffer:e.gpuBuffer,type:e.type,dims:t});case"ml-tensor":return new Ut({location:"ml-tensor",mlTensor:e.mlTensor,type:e.type,dims:t});default:throw new Error(`tensorReshape: tensor location ${e.location} is not supported`)}}}),Ut,nc=M(()=>{"use strict";OE(),RE(),zE(),BE(),Ut=class{constructor(e,t,r){c3();let i,n;if(typeof e=="object"&&"location"in e)switch(this.dataLocation=e.location,i=e.type,n=e.dims,e.location){case"cpu-pinned":{let s=Hi.get(i);if(!s)throw new TypeError(`unsupported type "${i}" to create tensor from pinned buffer`);if(!(e.data instanceof s))throw new TypeError(`buffer should be of type ${s.name}`);this.cpuData=e.data;break}case"texture":{if(i!=="float32")throw new TypeError(`unsupported type "${i}" to create tensor from texture`);this.gpuTextureData=e.texture,this.downloader=e.download,this.disposer=e.dispose;break}case"gpu-buffer":{if(i!=="float32"&&i!=="float16"&&i!=="int32"&&i!=="int64"&&i!=="uint32"&&i!=="uint8"&&i!=="bool"&&i!=="uint4"&&i!=="int4")throw new TypeError(`unsupported type "${i}" to create tensor from gpu buffer`);this.gpuBufferData=e.gpuBuffer,this.downloader=e.download,this.disposer=e.dispose;break}case"ml-tensor":{if(i!=="float32"&&i!=="float16"&&i!=="int32"&&i!=="int64"&&i!=="uint32"&&i!=="uint64"&&i!=="int8"&&i!=="uint8"&&i!=="bool"&&i!=="uint4"&&i!=="int4")throw new TypeError(`unsupported type "${i}" to create tensor from MLTensor`);this.mlTensorData=e.mlTensor,this.downloader=e.download,this.disposer=e.dispose;break}default:throw new Error(`Tensor constructor: unsupported location '${this.dataLocation}'`)}else{let s,o;if(typeof e=="string")if(i=e,o=r,e==="string"){if(!Array.isArray(t))throw new TypeError("A string tensor's data must be a string array.");s=t}else{let u=Hi.get(e);if(u===void 0)throw new TypeError(`Unsupported tensor type: ${e}.`);if(Array.isArray(t)){if(e==="float16"&&u===Uint16Array||e==="uint4"||e==="int4")throw new TypeError(`Creating a ${e} tensor from number array is not supported. Please use ${u.name} as data.`);e==="uint64"||e==="int64"?s=u.from(t,BigInt):s=u.from(t)}else if(t instanceof u)s=t;else if(t instanceof Uint8ClampedArray)if(e==="uint8")s=Uint8Array.from(t);else throw new TypeError("A Uint8ClampedArray tensor's data must be type of uint8");else if(e==="float16"&&t instanceof Uint16Array&&u!==Uint16Array)s=new globalThis.Float16Array(t.buffer,t.byteOffset,t.length);else throw new TypeError(`A ${i} tensor's data must be type of ${u}`)}else if(o=t,Array.isArray(e)){if(e.length===0)throw new TypeError("Tensor type cannot be inferred from an empty array.");let u=typeof e[0];if(u==="string")i="string",s=e;else if(u==="boolean")i="bool",s=Uint8Array.from(e);else throw new TypeError(`Invalid element type of data array: ${u}.`)}else if(e instanceof Uint8ClampedArray)i="uint8",s=Uint8Array.from(e);else{let u=Aa.get(e.constructor);if(u===void 0)throw new TypeError(`Unsupported type for tensor data: ${e.constructor}.`);i=u,s=e}if(o===void 0)o=[s.length];else if(!Array.isArray(o))throw new TypeError("A tensor's dims must be a number array");n=o,this.cpuData=s,this.dataLocation="cpu"}let a=h3(n);if(this.cpuData&&a!==this.cpuData.length&&!((i==="uint4"||i==="int4")&&Math.ceil(a/2)===this.cpuData.length))throw new Error(`Tensor's size(${a}) does not match data length(${this.cpuData.length}).`);this.type=i,this.dims=n,this.size=a}static async fromImage(e,t){return s3(e,t)}static fromTexture(e,t){return o3(e,t)}static fromGpuBuffer(e,t){return u3(e,t)}static fromMLTensor(e,t){return l3(e,t)}static fromPinnedBuffer(e,t,r){return d3(e,t,r)}toDataURL(e){return n3(this,e)}toImageData(e){return a3(this,e)}get data(){if(this.ensureValid(),!this.cpuData)throw new Error("The data is not on CPU. Use `getData()` to download GPU data to CPU, or use `texture` or `gpuBuffer` property to access the GPU data directly.");return this.cpuData}get location(){return this.dataLocation}get texture(){if(this.ensureValid(),!this.gpuTextureData)throw new Error("The data is not stored as a WebGL texture.");return this.gpuTextureData}get gpuBuffer(){if(this.ensureValid(),!this.gpuBufferData)throw new Error("The data is not stored as a WebGPU buffer.");return this.gpuBufferData}get mlTensor(){if(this.ensureValid(),!this.mlTensorData)throw new Error("The data is not stored as a WebNN MLTensor.");return this.mlTensorData}async getData(e){switch(this.ensureValid(),this.dataLocation){case"cpu":case"cpu-pinned":return this.data;case"texture":case"gpu-buffer":case"ml-tensor":{if(!this.downloader)throw new Error("The current tensor is not created with a specified data downloader.");if(this.isDownloading)throw new Error("The current tensor is being downloaded.");try{this.isDownloading=!0;let t=await this.downloader();return this.downloader=void 0,this.dataLocation="cpu",this.cpuData=t,e&&this.disposer&&(this.disposer(),this.disposer=void 0),t}finally{this.isDownloading=!1}}default:throw new Error(`cannot get data from location: ${this.dataLocation}`)}}dispose(){if(this.isDownloading)throw new Error("The current tensor is being downloaded.");this.disposer&&(this.disposer(),this.disposer=void 0),this.cpuData=void 0,this.gpuTextureData=void 0,this.gpuBufferData=void 0,this.mlTensorData=void 0,this.downloader=void 0,this.isDownloading=void 0,this.dataLocation="none"}ensureValid(){if(this.dataLocation==="none")throw new Error("The tensor is disposed.")}reshape(e){if(this.ensureValid(),this.downloader||this.disposer)throw new Error("Cannot reshape a tensor that owns GPU resource.");return p3(this,e)}}}),Jt,f3=M(()=>{"use strict";nc(),Jt=Ut}),m3,NE=M(()=>{"use strict";tc(),r3(),f3(),rc(),m3=class g3{constructor(t,r){this.handler=t,this.backend=r}async run(t,r,i){er(),Yi("InferenceSession.run");let n={},a={};if(typeof t!="object"||t===null||t instanceof Jt||Array.isArray(t))throw new TypeError("'feeds' must be an object that use input names as keys and OnnxValue as corresponding values.");let s=!0;if(typeof r=="object"){if(r===null)throw new TypeError("Unexpected argument[1]: cannot be null.");if(r instanceof Jt)throw new TypeError("'fetches' cannot be a Tensor");if(Array.isArray(r)){if(r.length===0)throw new TypeError("'fetches' cannot be an empty array.");s=!1;for(let h of r){if(typeof h!="string")throw new TypeError("'fetches' must be a string array or an object.");if(this.outputNames.indexOf(h)===-1)throw new RangeError(`'fetches' contains invalid output name: ${h}.`);n[h]=null}if(typeof i=="object"&&i!==null)a=i;else if(typeof i<"u")throw new TypeError("'options' must be an object.")}else{let h=!1,p=Object.getOwnPropertyNames(r);for(let f of this.outputNames)if(p.indexOf(f)!==-1){let g=r[f];(g===null||g instanceof Jt)&&(h=!0,s=!1,n[f]=g)}if(h){if(typeof i=="object"&&i!==null)a=i;else if(typeof i<"u")throw new TypeError("'options' must be an object.")}else a=r}}else if(typeof r<"u")throw new TypeError("Unexpected argument[1]: must be 'fetches' or 'options'.");for(let h of this.inputNames)if(typeof t[h]>"u")throw new Error(`input '${h}' is missing in 'feeds'.`);if(s)for(let h of this.outputNames)n[h]=null;let o;if(a.activeLoraAdapters!==void 0){if(!Array.isArray(a.activeLoraAdapters))throw new TypeError("'activeLoraAdapters' must be an array.");o=a.activeLoraAdapters.map(h=>{if(!(h instanceof ic))throw new TypeError("'activeLoraAdapters' must be an array of LoraAdapter objects.");if(h.backend!==this.backend)throw new Error("LoRA adapter was created by a different backend than the session.");return h.handler})}let u=await this.handler.run(t,n,a,o),d={};for(let h in u)if(Object.hasOwnProperty.call(u,h)){let p=u[h];p instanceof Jt?d[h]=p:d[h]=new Jt(p.type,p.data,p.dims)}return Zi("InferenceSession.run"),Ft(),d}async release(){return this.handler.dispose()}static async create(t,r,i,n){er(),Yi("InferenceSession.create");let a,s={};if(typeof t=="string"){if(a=t,typeof r=="object"&&r!==null)s=r;else if(typeof r<"u")throw new TypeError("'options' must be an object.")}else if(t instanceof Uint8Array){if(a=t,typeof r=="object"&&r!==null)s=r;else if(typeof r<"u")throw new TypeError("'options' must be an object.")}else if(t instanceof ArrayBuffer||typeof SharedArrayBuffer<"u"&&t instanceof SharedArrayBuffer){let h=t,p=0,f=t.byteLength;if(typeof r=="object"&&r!==null)s=r;else if(typeof r=="number"){if(p=r,!Number.isSafeInteger(p))throw new RangeError("'byteOffset' must be an integer.");if(p<0||p>=h.byteLength)throw new RangeError(`'byteOffset' is out of range [0, ${h.byteLength}).`);if(f=t.byteLength-p,typeof i=="number"){if(f=i,!Number.isSafeInteger(f))throw new RangeError("'byteLength' must be an integer.");if(f<=0||p+f>h.byteLength)throw new RangeError(`'byteLength' is out of range (0, ${h.byteLength-p}].`);if(typeof n=="object"&&n!==null)s=n;else if(typeof n<"u")throw new TypeError("'options' must be an object.")}else if(typeof i<"u")throw new TypeError("'byteLength' must be a number.")}else if(typeof r<"u")throw new TypeError("'options' must be an object.");a=new Uint8Array(h,p,f)}else throw new TypeError("Unexpected argument[0]: must be 'path' or 'buffer'.");let[o,u]=await Qy(s),d=await o.createInferenceSessionHandler(a,u);return Zi("InferenceSession.create"),Ft(),new g3(d,o)}startProfiling(){this.handler.startProfiling()}endProfiling(){this.handler.endProfiling()}get inputNames(){return this.handler.inputNames}get outputNames(){return this.handler.outputNames}get inputMetadata(){return this.handler.inputMetadata}get outputMetadata(){return this.handler.outputMetadata}}}),bo,ME=M(()=>{"use strict";NE(),bo=m3}),y3,DE=M(()=>{"use strict";r3(),y3=ic}),LE=M(()=>{"use strict"}),PE=M(()=>{"use strict"}),UE=M(()=>{"use strict"}),FE=M(()=>{"use strict"}),GE={};Pn(GE,{InferenceSession:()=>bo,LoraAdapter:()=>y3,TRACE:()=>po,TRACE_EVENT_BEGIN:()=>Yi,TRACE_EVENT_END:()=>Zi,TRACE_FUNC_BEGIN:()=>er,TRACE_FUNC_END:()=>Ft,Tensor:()=>Jt,env:()=>Le,registerBackend:()=>Nn});var Vt=M(()=>{"use strict";IE(),CE(),ME(),DE(),f3(),LE(),PE(),rc(),UE(),FE()}),ac=M(()=>{"use strict"}),_3={};Pn(_3,{default:()=>w3});var Fl,Gl,w3,VE=M(()=>{"use strict";Iv(),tn(),sc(),Fl="ort-wasm-proxy-worker",Gl=globalThis.self?.name===Fl,Gl&&(self.onmessage=e=>{let{type:t,in:r}=e.data;try{switch(t){case"init-wasm":oc(r.wasm).then(()=>{Ec(r).then(()=>{postMessage({type:t})},i=>{postMessage({type:t,err:i})})},i=>{postMessage({type:t,err:i})});break;case"init-ep":{let{epName:i,env:n}=r;kc(n,i).then(()=>{postMessage({type:t})},a=>{postMessage({type:t,err:a})});break}case"copy-from":{let{buffer:i}=r,n=vo(i);postMessage({type:t,out:n});break}case"create":{let{model:i,options:n}=r;Tc(i,n).then(a=>{postMessage({type:t,out:a})},a=>{postMessage({type:t,err:a})});break}case"release":Sc(r),postMessage({type:t});break;case"run":{let{sessionId:i,inputIndices:n,inputs:a,outputIndices:s,options:o}=r;Ic(i,n,a,s,new Array(s.length).fill(null),o).then(u=>{u.some(d=>d[3]!=="cpu")?postMessage({type:t,err:"Proxy does not support non-cpu tensor location."}):postMessage({type:t,out:u},Cc([...a,...u]))},u=>{postMessage({type:t,err:u})});break}case"end-profiling":Ac(r),postMessage({type:t});break;default:}}catch(i){postMessage({type:t,err:i})}}),w3=Gl?null:e=>new Worker(e??Pt,{type:"module",name:Fl})}),v3={};Pn(v3,{default:()=>b3});async function f0(e={}){var t=e,r=!!globalThis.window,i=!!globalThis.WorkerGlobalScope,n=i&&self.name?.startsWith("em-pthread");t.mountExternalData=(l,c)=>{l.startsWith("./")&&(l=l.substring(2)),(t.jd||(t.jd=new Map)).set(l,c)},t.unmountExternalData=()=>{delete t.jd,delete t.ke,delete t.je,delete t.le},globalThis.SharedArrayBuffer??new WebAssembly.Memory({initial:0,maximum:0,shared:!0}).buffer.constructor;let a=l=>async(...c)=>{try{if(t.hd)throw Error("Session already started");let _=t.hd={Vd:c[0],errors:[]},m=await l(...c);if(t.hd!==_)throw Error("Session mismatch");t.pd?.flush();let $=_.errors;if(0<$.length){let S=await Promise.all($);if(S=S.filter(C=>C),0<S.length)throw Error(S.join(`
`))}return m}finally{t.hd=null}};t.jsepInit=(l,c)=>{if(l==="webgpu"){[t.pd,t.Ld,t.Pd,t.rd,t.Od,t.ic,t.Qd,t.Sd,t.Md,t.Nd,t.Rd]=c;let _=t.pd;t.jsepRegisterBuffer=(m,$,S,C)=>_.registerBuffer(m,$,S,C),t.jsepGetBuffer=m=>_.getBuffer(m),t.jsepCreateDownloader=(m,$,S)=>_.createDownloader(m,$,S),t.jsepOnCreateSession=m=>{_.onCreateSession(m)},t.jsepOnReleaseSession=m=>{_.onReleaseSession(m)},t.jsepOnRunStart=m=>_.onRunStart(m),t.Td=(m,$)=>{_.upload(m,$)}}else if(l==="webnn"){let _=c[0];[t.ce,t.Cd,t.webnnEnsureTensor,t.Dd,t.webnnDownloadTensor,t.be,t.webnnEnableTraceEvent]=c.slice(1),t.webnnReleaseTensorId=t.Cd,t.webnnUploadTensor=t.Dd,t.webnnRegisterMLContext=t.be,t.webnnOnRunStart=m=>_.onRunStart(m),t.webnnOnRunEnd=_.onRunEnd.bind(_),t.webnnOnReleaseSession=m=>{_.onReleaseSession(m)},t.webnnCreateMLTensorDownloader=(m,$)=>_.createMLTensorDownloader(m,$),t.webnnRegisterMLTensor=(m,$,S,C)=>_.registerMLTensor(m,$,S,C),t.webnnCreateMLContext=m=>_.createMLContext(m),t.webnnRegisterGraphInput=_.registerGraphInput.bind(_),t.webnnIsGraphInput=_.isGraphInput.bind(_),t.webnnRegisterGraphOutput=_.registerGraphOutput.bind(_),t.webnnIsGraphOutput=_.isGraphOutput.bind(_),t.webnnCreateTemporaryTensor=_.createTemporaryTensor.bind(_),t.webnnIsGraphInputOutputTypeSupported=_.isGraphInputOutputTypeSupported.bind(_)}};let s=()=>{let l=c=>(..._)=>{let m=_r;return _=c(..._),_r!=m?new Promise(($,S)=>{Lo={resolve:$,reject:S}}):_};(c=>{for(let _ of c)t[_]=l(t[_])})("_OrtAppendExecutionProvider _OrtAppendExecutionProviderV2 _OrtCreateSession _OrtRun _OrtRunWithBinding _OrtBindInput".split(" ")),a!==void 0&&(t._OrtRun=a(t._OrtRun),t._OrtRunWithBinding=a(t._OrtRunWithBinding)),s=void 0};t.asyncInit=()=>{s?.()};var o,u,d=(l,c)=>{throw c},h=mr.url,p="";if(r||i){try{p=new URL(".",h).href}catch{}i&&(u=l=>{var c=new XMLHttpRequest;return c.open("GET",l,!1),c.responseType="arraybuffer",c.send(null),new Uint8Array(c.response)}),o=async l=>{if(O(l))return new Promise((_,m)=>{var $=new XMLHttpRequest;$.open("GET",l,!0),$.responseType="arraybuffer",$.onload=()=>{$.status==200||$.status==0&&$.response?_($.response):m($.status)},$.onerror=m,$.send(null)});var c=await fetch(l,{credentials:"same-origin"});if(c.ok)return c.arrayBuffer();throw Error(c.status+" : "+c.url)}}var f,g,y,b,E,v,w=console.log.bind(console),k=console.error.bind(console),T=w,I=k,A=!1,O=l=>l.startsWith("file://");function x(){ti.buffer!=te.buffer&&j()}if(n){let l=function(c){try{var _=c.data,m=_.bd;if(m==="load"){let $=[];self.onmessage=S=>$.push(S),v=()=>{postMessage({bd:"loaded"});for(let S of $)l(S);self.onmessage=l};for(let S of _.Hd)t[S]&&!t[S].proxy||(t[S]=(...C)=>{postMessage({bd:"callHandler",Fd:S,args:C})},S=="print"&&(T=t[S]),S=="printErr"&&(I=t[S]));ti=_.Zd,j(),g=_.$d,yt(),Ha()}else if(m==="run"){(function($){var S=(x(),F)[$+52>>>2>>>0];$=(x(),F)[$+56>>>2>>>0],qh(S,S-$),me(S)})(_.ad),Vo(_.ad,0,0,1,0,0),qc(),No(_.ad),V||(Ph(),V=!0);try{Yv(_.Xd,_.nd)}catch($){if($!="unwind")throw $}}else _.target!=="setimmediate"&&(m==="checkMailbox"?V&&Ua():m&&(I(`worker: received unknown command ${m}`),I(_)))}catch($){throw Uh(),$}};var D=l,V=!1;self.onunhandledrejection=c=>{throw c.reason||c},self.onmessage=l}var te,Y,ie,ne,R,F,P,we,oe,ce,L,H=!1;function j(){var l=ti.buffer;t.HEAP8=te=new Int8Array(l),ie=new Int16Array(l),t.HEAPU8=Y=new Uint8Array(l),ne=new Uint16Array(l),t.HEAP32=R=new Int32Array(l),t.HEAPU32=F=new Uint32Array(l),P=new Float32Array(l),we=new Float64Array(l),oe=new BigInt64Array(l),ce=new BigUint64Array(l)}function K(){H=!0,n?v():Br.vb()}function Pe(l){throw I(l="Aborted("+l+")"),A=!0,l=new WebAssembly.RuntimeError(l+". Build with -sASSERTIONS for more info."),E?.(l),l}function tr(){return{a:{na:b4,jb:v4,g:Zv,G:Qv,f:Jv,o:eb,h:tb,$:rb,b:ib,S:nb,Ja:Zc,n:ab,aa:th,_a:rh,Fa:ih,Ha:nh,$a:ah,Ya:sh,Ra:oh,Xa:uh,la:lh,Ga:dh,Da:ch,Za:hh,Ea:ph,eb:sb,ga:ub,ya:lb,wa:cb,fa:pb,N:fb,I:mb,xa:gb,_:xb,za:Eb,Ua:kb,Ba:Sb,Ka:Ib,ua:Ab,ha:Cb,Ta:No,bb:Ob,Q:Nb,r:Ub,c:zo,kb:Fb,y:Gb,M:Vb,D:Wb,m:qb,s:bh,lb:jb,J:Hb,R:Kb,j:Xb,u:Yb,q:Zb,k:Qb,Oa:Jb,Pa:e4,Qa:t4,Ma:kh,Na:Th,va:Sh,gb:i4,db:s4,v:o4,ba:u4,ia:l4,cb:n4,V:d4,ab:c4,Ca:h4,F:r4,U:p4,ma:qa,Aa:m4,ib:f4,hb:g4,Va:Oh,Wa:Rh,Ia:Io,T:zh,La:Bh,ka:Nh,Sa:Mh,ja:Dh,nb:a$,oa:e$,ob:n$,pa:J4,H:G4,e:k4,t:x4,w:$4,B:M4,pb:Y4,Z:X4,x:A4,qa:Z4,X:t$,ca:K4,qb:H4,ea:S4,O:D4,sb:W4,ra:j4,tb:V4,L:U4,Y:Q4,d:E4,A:I4,l:T4,mb:s$,p:O4,z:R4,C:C4,E:z4,K:L4,sa:F4,P:r$,da:P4,W:i$,ub:N4,ta:B4,rb:q4,i:_4,a:ti,fb:So}}}async function yt(){function l(m,$){var S=Br=m.exports;m={};for(let[C,B]of Object.entries(S))typeof B=="function"?(S=Rb(B),m[C]=S):m[C]=B;return Br=m,Br=(function(){var C=Br,B=W=>fe=>W(fe)>>>0,U=W=>()=>W()>>>0;return(C=Object.assign({},C)).wb=B(C.wb),C.ec=U(C.ec),C.gc=B(C.gc),C.uc=B(C.uc),C.vc=U(C.vc),C.zc=B(C.zc),C})(),Vc.push(Br.hc),Lh=(m=Br).wb,Ph=m.xb,t._OrtInit=m.yb,t._OrtGetLastError=m.zb,t._OrtCreateSessionOptions=m.Ab,t._OrtAppendExecutionProvider=m.Bb,t._OrtGetEpDevices=m.Cb,t._OrtEpDevice_EpName=m.Db,t._OrtAppendExecutionProviderV2=m.Eb,t._OrtAddFreeDimensionOverride=m.Fb,t._OrtAddSessionConfigEntry=m.Gb,t._OrtReleaseSessionOptions=m.Hb,t._OrtCreateSession=m.Ib,t._OrtReleaseSession=m.Jb,t._OrtGetInputOutputCount=m.Kb,t._OrtGetInputOutputMetadata=m.Lb,t._OrtFree=m.Mb,t._OrtCreateTensor=m.Nb,t._OrtGetTensorData=m.Ob,t._OrtReleaseTensor=m.Pb,t._OrtCreateLoraAdapter=m.Qb,t._OrtReleaseLoraAdapter=m.Rb,t._OrtCreateRunOptions=m.Sb,t._OrtAddRunConfigEntry=m.Tb,t._OrtRunOptionsAddActiveLoraAdapter=m.Ub,t._OrtReleaseRunOptions=m.Vb,t._OrtCreateBinding=m.Wb,t._OrtBindInput=m.Xb,t._OrtBindOutput=m.Yb,t._OrtClearBoundOutputs=m.Zb,t._OrtReleaseBinding=m._b,t._OrtRunWithBinding=m.$b,t._OrtRun=m.ac,t._OrtEndProfiling=m.bc,t._JsepOutput=m.cc,t._JsepGetNodeName=m.dc,ja=m.ec,wr=t._free=m.fc,Wn=t._malloc=m.gc,Vo=m.jc,Uh=m.kc,Fh=m.lc,Gh=m.mc,Wo=m.nc,Vh=m.oc,Wh=m.pc,_e=m.qc,qn=m.rc,qh=m.sc,me=m.tc,qo=m.uc,ye=m.vc,jh=m.wc,jo=m.xc,Hh=m.yc,Kh=m.zc,Xh=m.Ac,Ho=m.Bc,Yh=m.Cc,Zh=m.Dc,Qh=m.Ec,Jh=m.Fc,ep=m.Gc,tp=m.Hc,rp=m.Ic,ip=m.Jc,np=m.Kc,ap=m.Lc,sp=m.Mc,op=m.Nc,up=m.Oc,lp=m.Pc,dp=m.Qc,cp=m.Rc,hp=m.Sc,pp=m.Tc,fp=m.Uc,mp=m.Vc,gp=m.Wc,yp=m.Xc,_p=m.Yc,wp=m._c,vp=m.$c,bp=m.kd,$p=m.ld,xp=m.qd,Ep=m.vd,kp=m.wd,Tp=m.xd,Sp=m.yd,Ip=m.zd,Ap=m.Ad,Cp=m.Bd,Op=m.Gd,Rp=m.Jd,zp=m.fe,Bp=m.ge,Np=m.he,Mp=m.ie,g=$,Br}var c,_=tr();return t.instantiateWasm?new Promise(m=>{t.instantiateWasm(_,($,S)=>{m(l($,S))})}):n?l(new WebAssembly.Instance(g,tr()),g):(L??=t.locateFile?t.locateFile?t.locateFile("ort-wasm-simd-threaded.jsep.wasm",p):p+"ort-wasm-simd-threaded.jsep.wasm":new URL("ort-wasm-simd-threaded.jsep.wasm",mr.url).href,c=await(async function(m){var $=L;if(!f&&!O($))try{var S=fetch($,{credentials:"same-origin"});return await WebAssembly.instantiateStreaming(S,m)}catch(C){I(`wasm streaming compile failed: ${C}`),I("falling back to ArrayBuffer instantiation")}return(async function(C,B){try{var U=await(async function(W){if(!f)try{var fe=await o(W);return new Uint8Array(fe)}catch{}if(W==L&&f)W=new Uint8Array(f);else{if(!u)throw"both async and sync fetching of the wasm failed";W=u(W)}return W})(C);return await WebAssembly.instantiate(U,B)}catch(W){I(`failed to asynchronously prepare wasm: ${W}`),Pe(W)}})($,m)})(_),l(c.instance,c.module))}class tt{name="ExitStatus";constructor(c){this.message=`Program terminated with exit(${c})`,this.status=c}}var rt=l=>{l.terminate(),l.onmessage=()=>{}},Jr=[],Ye=0,Fe=null,Wt=l=>{ei.length==0&&(Hc(),jc(ei[0]));var c=ei.pop();if(!c)return 6;Gn.push(c),wi[l.ad]=c,c.ad=l.ad;var _={bd:"run",Xd:l.Wd,nd:l.nd,ad:l.ad};return c.postMessage(_,l.ud),0},gr=0,Ue=(l,c,..._)=>{var m,$=16*_.length,S=ye(),C=qo($),B=C>>>3;for(m of _)typeof m=="bigint"?((x(),oe)[B++>>>0]=1n,(x(),oe)[B++>>>0]=m):((x(),oe)[B++>>>0]=0n,(x(),we)[B++>>>0]=m);return l=Fh(l,0,$,C,c),me(S),l};function So(l){if(n)return Ue(0,1,l);if(y=l,!(0<gr)){for(var c of Gn)rt(c);for(c of ei)rt(c);ei=[],Gn=[],wi={},A=!0}d(0,new tt(l))}function Gc(l){if(n)return Ue(1,0,l);Io(l)}var Io=l=>{if(y=l,n)throw Gc(l),"unwind";So(l)},ei=[],Gn=[],Vc=[],wi={},Wc=l=>{var c=l.ad;delete wi[c],ei.push(l),Gn.splice(Gn.indexOf(l),1),l.ad=0,Gh(c)};function qc(){Vc.forEach(l=>l())}var jc=l=>new Promise(c=>{l.onmessage=$=>{var S=$.data;if($=S.bd,S.md&&S.md!=ja()){var C=wi[S.md];C?C.postMessage(S,S.ud):I(`Internal error! Worker sent a message "${$}" to target pthread ${S.md}, but that thread no longer exists!`)}else $==="checkMailbox"?Ua():$==="spawnThread"?Wt(S):$==="cleanupThread"?Pa(()=>{Wc(wi[S.Yd])}):$==="loaded"?(l.loaded=!0,c(l)):S.target==="setimmediate"?l.postMessage(S):$==="uncaughtException"?l.onerror(S.error):$==="callHandler"?t[S.Fd](...S.args):$&&I(`worker sent an unknown command ${$}`)},l.onerror=$=>{throw I(`worker sent an error! ${$.filename}:${$.lineno}: ${$.message}`),$};var _,m=[];for(_ of[])t.propertyIsEnumerable(_)&&m.push(_);l.postMessage({bd:"load",Hd:m,Zd:ti,$d:g})});function Hc(){var l=new Worker((()=>{let c=URL;return mr.url>"file:"&&mr.url<"file;"?new c("ort.bundle.min.mjs",mr.url):new URL(mr.url)})(),{type:"module",workerData:"em-pthread",name:"em-pthread"});ei.push(l)}var ti,Yv=(l,c)=>{gr=0,l=Ho(l,c),0<gr?y=l:Wo(l)},Ma=[],Da=0;function Zv(l){var c=new Ao(l>>>=0);return(x(),te)[c.cd+12>>>0]==0&&(Kc(c,!0),Da--),Xc(c,!1),Ma.push(c),Kh(l)}var nn=0,Qv=()=>{_e(0,0);var l=Ma.pop();jh(l.od),nn=0};function Kc(l,c){c=c?1:0,(x(),te)[l.cd+12>>>0]=c}function Xc(l,c){c=c?1:0,(x(),te)[l.cd+13>>>0]=c}class Ao{constructor(c){this.od=c,this.cd=c-24}}var Co=l=>{var c=nn;if(!c)return qn(0),0;var _=new Ao(c);(x(),F)[_.cd+16>>>2>>>0]=c;var m=(x(),F)[_.cd+4>>>2>>>0];if(!m)return qn(0),c;for(var $ of l){if($===0||$===m)break;if(Hh($,m,_.cd+16))return qn($),c}return qn(m),c};function Jv(){return Co([])}function eb(l){return Co([l>>>0])}function tb(l,c,_,m){return Co([l>>>0,c>>>0,_>>>0,m>>>0])}var rb=()=>{var l=Ma.pop();l||Pe("no exception to throw");var c=l.od;throw(x(),te)[l.cd+13>>>0]==0&&(Ma.push(l),Xc(l,!0),Kc(l,!1),Da++),jo(c),nn=c};function ib(l,c,_){var m=new Ao(l>>>=0);throw c>>>=0,_>>>=0,(x(),F)[m.cd+16>>>2>>>0]=0,(x(),F)[m.cd+4>>>2>>>0]=c,(x(),F)[m.cd+8>>>2>>>0]=_,jo(l),Da++,nn=l}var nb=()=>Da;function Yc(l,c,_,m){return n?Ue(2,1,l,c,_,m):Zc(l,c,_,m)}function Zc(l,c,_,m){if(l>>>=0,c>>>=0,_>>>=0,m>>>=0,!globalThis.SharedArrayBuffer)return 6;var $=[];return n&&$.length===0?Yc(l,c,_,m):(l={Wd:_,ad:l,nd:m,ud:$},n?(l.bd="spawnThread",postMessage(l,$),0):Wt(l))}function ab(l){throw nn||=l>>>0,nn}var Qc=globalThis.TextDecoder&&new TextDecoder,Jc=(l,c,_,m)=>{if(_=c+_,m)return _;for(;l[c]&&!(c>=_);)++c;return c},eh=(l,c=0,_,m)=>{if(16<(_=Jc(l,c>>>=0,_,m))-c&&l.buffer&&Qc)return Qc.decode(l.buffer instanceof ArrayBuffer?l.subarray(c,_):l.slice(c,_));for(m="";c<_;){var $=l[c++];if(128&$){var S=63&l[c++];if((224&$)==192)m+=String.fromCharCode((31&$)<<6|S);else{var C=63&l[c++];65536>($=(240&$)==224?(15&$)<<12|S<<6|C:(7&$)<<18|S<<12|C<<6|63&l[c++])?m+=String.fromCharCode($):($-=65536,m+=String.fromCharCode(55296|$>>10,56320|1023&$))}}else m+=String.fromCharCode($)}return m},it=(l,c,_)=>(l>>>=0)?eh((x(),Y),l,c,_):"";function th(l,c,_){return n?Ue(3,1,l,c,_):0}function rh(l,c){if(n)return Ue(4,1,l,c)}function ih(l,c){if(n)return Ue(5,1,l,c)}function nh(l,c,_){if(n)return Ue(6,1,l,c,_)}function ah(l,c,_){return n?Ue(7,1,l,c,_):0}function sh(l,c){if(n)return Ue(8,1,l,c)}function oh(l,c,_){if(n)return Ue(9,1,l,c,_)}function uh(l,c,_,m){if(n)return Ue(10,1,l,c,_,m)}function lh(l,c,_,m){if(n)return Ue(11,1,l,c,_,m)}function dh(l,c,_,m){if(n)return Ue(12,1,l,c,_,m)}function ch(l){if(n)return Ue(13,1,l)}function hh(l,c){if(n)return Ue(14,1,l,c)}function ph(l,c,_){if(n)return Ue(15,1,l,c,_)}var sb=()=>Pe(""),yr=l=>{l>>>=0;for(var c="";;){var _=(x(),Y)[l++>>>0];if(!_)return c;c+=String.fromCharCode(_)}},Oo={},Ro={},ob={},an=class extends Error{constructor(l){super(l),this.name="BindingError"}};function zr(l,c,_={}){return(function(m,$,S={}){var C=$.name;if(!m)throw new an(`type "${C}" must have a positive integer typeid pointer`);if(Ro.hasOwnProperty(m)){if(S.Id)return;throw new an(`Cannot register type '${C}' twice`)}Ro[m]=$,delete ob[m],Oo.hasOwnProperty(m)&&($=Oo[m],delete Oo[m],$.forEach(B=>B()))})(l,c,_)}var fh=(l,c,_)=>{switch(c){case 1:return _?m=>(x(),te)[m>>>0]:m=>(x(),Y)[m>>>0];case 2:return _?m=>(x(),ie)[m>>>1>>>0]:m=>(x(),ne)[m>>>1>>>0];case 4:return _?m=>(x(),R)[m>>>2>>>0]:m=>(x(),F)[m>>>2>>>0];case 8:return _?m=>(x(),oe)[m>>>3>>>0]:m=>(x(),ce)[m>>>3>>>0];default:throw new TypeError(`invalid integer width (${c}): ${l}`)}};function ub(l,c,_,m,$){l>>>=0,_>>>=0,c=yr(c>>>0);let S=C=>C;if(m=m===0n){let C=8*_;S=B=>BigInt.asUintN(C,B),$=S($)}zr(l,{name:c,Zc:S,ed:(C,B)=>(typeof B=="number"&&(B=BigInt(B)),B),dd:fh(c,_,!m),gd:null})}function lb(l,c,_,m){zr(l>>>=0,{name:c=yr(c>>>0),Zc:function($){return!!$},ed:function($,S){return S?_:m},dd:function($){return this.Zc((x(),Y)[$>>>0])},gd:null})}var mh=[],vi=[0,1,,1,null,1,!0,1,!1,1];function zo(l){9<(l>>>=0)&&--vi[l+1]===0&&(vi[l]=void 0,mh.push(l))}var qt=l=>{if(!l)throw new an(`Cannot use deleted val. handle = ${l}`);return vi[l]},rr=l=>{switch(l){case void 0:return 2;case null:return 4;case!0:return 6;case!1:return 8;default:let c=mh.pop()||vi.length;return vi[c]=l,vi[c+1]=1,c}};function Bo(l){return this.Zc((x(),F)[l>>>2>>>0])}var db={name:"emscripten::val",Zc:l=>{var c=qt(l);return zo(l),c},ed:(l,c)=>rr(c),dd:Bo,gd:null};function cb(l){return zr(l>>>0,db)}var hb=(l,c)=>{switch(c){case 4:return function(_){return this.Zc((x(),P)[_>>>2>>>0])};case 8:return function(_){return this.Zc((x(),we)[_>>>3>>>0])};default:throw new TypeError(`invalid float width (${c}): ${l}`)}};function pb(l,c,_){_>>>=0,zr(l>>>=0,{name:c=yr(c>>>0),Zc:m=>m,ed:(m,$)=>$,dd:hb(c,_),gd:null})}function fb(l,c,_,m,$){l>>>=0,_>>>=0,c=yr(c>>>0);let S=B=>B;if(m===0){var C=32-8*_;S=B=>B<<C>>>C,$=S($)}zr(l,{name:c,Zc:S,ed:(B,U)=>U,dd:fh(c,_,m!==0),gd:null})}function mb(l,c,_){function m(S){var C=(x(),F)[S>>>2>>>0];return S=(x(),F)[S+4>>>2>>>0],new $((x(),te).buffer,S,C)}var $=[Int8Array,Uint8Array,Int16Array,Uint16Array,Int32Array,Uint32Array,Float32Array,Float64Array,BigInt64Array,BigUint64Array][c];zr(l>>>=0,{name:_=yr(_>>>0),Zc:m,dd:m},{Id:!0})}var ri=(l,c,_)=>{var m=(x(),Y);if(c>>>=0,0<_){var $=c;_=c+_-1;for(var S=0;S<l.length;++S){var C=l.codePointAt(S);if(127>=C){if(c>=_)break;m[c++>>>0]=C}else if(2047>=C){if(c+1>=_)break;m[c++>>>0]=192|C>>6,m[c++>>>0]=128|63&C}else if(65535>=C){if(c+2>=_)break;m[c++>>>0]=224|C>>12,m[c++>>>0]=128|C>>6&63,m[c++>>>0]=128|63&C}else{if(c+3>=_)break;m[c++>>>0]=240|C>>18,m[c++>>>0]=128|C>>12&63,m[c++>>>0]=128|C>>6&63,m[c++>>>0]=128|63&C,S++}}m[c>>>0]=0,l=c-$}else l=0;return l},La=l=>{for(var c=0,_=0;_<l.length;++_){var m=l.charCodeAt(_);127>=m?c++:2047>=m?c+=2:55296<=m&&57343>=m?(c+=4,++_):c+=3}return c};function gb(l,c){zr(l>>>=0,{name:c=yr(c>>>0),Zc(_){var m=(x(),F)[_>>>2>>>0];return m=it(_+4,m,!0),wr(_),m},ed(_,m){m instanceof ArrayBuffer&&(m=new Uint8Array(m));var $=typeof m=="string";if(!($||ArrayBuffer.isView(m)&&m.BYTES_PER_ELEMENT==1))throw new an("Cannot pass non-string to std::string");var S=$?La(m):m.length,C=Wn(4+S+1),B=C+4;return(x(),F)[C>>>2>>>0]=S,$?ri(m,B,S+1):(x(),Y).set(m,B>>>0),_!==null&&_.push(wr,C),C},dd:Bo,gd(_){wr(_)}})}var gh=globalThis.TextDecoder?new TextDecoder("utf-16le"):void 0,yb=(l,c,_)=>{if(l>>>=1,16<(c=Jc((x(),ne),l,c/2,_))-l&&gh)return gh.decode((x(),ne).slice(l,c));for(_="";l<c;++l){var m=(x(),ne)[l>>>0];_+=String.fromCharCode(m)}return _},_b=(l,c,_)=>{if(_??=2147483647,2>_)return 0;var m=c;_=(_-=2)<2*l.length?_/2:l.length;for(var $=0;$<_;++$){var S=l.charCodeAt($);(x(),ie)[c>>>1>>>0]=S,c+=2}return(x(),ie)[c>>>1>>>0]=0,c-m},wb=l=>2*l.length,vb=(l,c,_)=>{var m="";l>>>=2;for(var $=0;!($>=c/4);$++){var S=(x(),F)[l+$>>>0];if(!S&&!_)break;m+=String.fromCodePoint(S)}return m},bb=(l,c,_)=>{if(c>>>=0,_??=2147483647,4>_)return 0;var m=c;_=m+_-4;for(var $=0;$<l.length;++$){var S=l.codePointAt($);if(65535<S&&$++,(x(),R)[c>>>2>>>0]=S,(c+=4)+4>_)break}return(x(),R)[c>>>2>>>0]=0,c-m},$b=l=>{for(var c=0,_=0;_<l.length;++_)65535<l.codePointAt(_)&&_++,c+=4;return c};function xb(l,c,_){if(l>>>=0,c>>>=0,_=yr(_>>>=0),c===2)var m=yb,$=_b,S=wb;else m=vb,$=bb,S=$b;zr(l,{name:_,Zc:C=>{var B=(x(),F)[C>>>2>>>0];return B=m(C+4,B*c,!0),wr(C),B},ed:(C,B)=>{if(typeof B!="string")throw new an(`Cannot pass non-string to C++ string type ${_}`);var U=S(B),W=Wn(4+U+c);return(x(),F)[W>>>2>>>0]=U/c,$(B,W+4,U+c),C!==null&&C.push(wr,W),W},dd:Bo,gd(C){wr(C)}})}function Eb(l,c){zr(l>>>=0,{Kd:!0,name:c=yr(c>>>0),Zc:()=>{},ed:()=>{}})}function kb(l){Vo(l>>>0,!i,1,!r,131072,!1),qc()}var Pa=l=>{if(!A)try{if(l(),!(0<gr))try{n?ja()&&Wo(y):Io(y)}catch(c){c instanceof tt||c=="unwind"||d(0,c)}}catch(c){c instanceof tt||c=="unwind"||d(0,c)}},Tb=!Atomics.waitAsync||globalThis.navigator?.userAgent&&91>Number((navigator.userAgent.match(/Chrom(e|ium)\/([0-9]+)\./)||[])[2]);function No(l){l>>>=0,Tb||(Atomics.waitAsync((x(),R),l>>>2,l).value.then(Ua),l+=128,Atomics.store((x(),R),l>>>2,1))}var Ua=()=>Pa(()=>{var l=ja();l&&(No(l),Wh())});function Sb(l,c){(l>>>=0)==c>>>0?setTimeout(Ua):n?postMessage({md:l,bd:"checkMailbox"}):(l=wi[l])&&l.postMessage({bd:"checkMailbox"})}var Mo=[];function Ib(l,c,_,m,$){for(c>>>=0,$>>>=0,Mo.length=0,_=$>>>3,m=$+m>>>3;_<m;){var S;S=(x(),oe)[_++>>>0]?(x(),oe)[_++>>>0]:(x(),we)[_++>>>0],Mo.push(S)}return(c?Ko[c]:w4[l])(...Mo)}var Ab=()=>{gr=0};function Cb(l){l>>>=0,n?postMessage({bd:"cleanupThread",Yd:l}):Wc(wi[l])}function Ob(l){}var Fa=l=>{try{l()}catch(c){Pe(c)}};function Rb(l){var c=(..._)=>{Ga.push(l);try{return l(..._)}finally{A||(Ga.pop(),_r&&ii===1&&Ga.length===0&&(ii=0,gr+=1,Fa(Bp),typeof Fibers<"u"&&Fibers.ne()))}};return wh.set(l,c),c}var ii=0,_r=null,yh=0,Ga=[],Do=new Map,_h=new Map,wh=new Map,zb=0,Lo=null,Bb=[],vh=l=>(function(c){if(!A){if(ii===0){var _=!1,m=!1;c(($=0)=>{if(!A&&(yh=$,_=!0,m)){ii=2,Fa(()=>Np(_r)),typeof MainLoop<"u"&&MainLoop.Ed&&MainLoop.resume(),$=!1;try{var S=(function(){var U=(x(),R)[_r+8>>>2>>>0];return U=_h.get(U),U=wh.get(U),--gr,U()})()}catch(U){S=U,$=!0}var C=!1;if(!_r){var B=Lo;B&&(Lo=null,($?B.reject:B.resolve)(S),C=!0)}if($&&!C)throw S}}),m=!0,_||(ii=1,_r=(function(){var $=Wn(65548),S=$+12;if((x(),F)[$>>>2>>>0]=S,(x(),F)[$+4>>>2>>>0]=S+65536,S=Ga[0],!Do.has(S)){var C=zb++;Do.set(S,C),_h.set(C,S)}return S=Do.get(S),(x(),R)[$+8>>>2>>>0]=S,$})(),typeof MainLoop<"u"&&MainLoop.Ed&&MainLoop.pause(),Fa(()=>zp(_r)))}else ii===2?(ii=0,Fa(Mp),wr(_r),_r=null,Bb.forEach(Pa)):Pe(`invalid state: ${ii}`);return yh}})(c=>{l().then(c)});function Nb(l){return l>>>=0,vh(async()=>{var c=await qt(l);return rr(c)})}var Po=[],Mb=l=>{var c=Po.length;return Po.push(l),c},Db=(l,c)=>{for(var _=Array(l),m=0;m<l;++m){var $=m,S=(x(),F)[c+4*m>>>2>>>0],C=Ro[S];if(C===void 0)throw l=`parameter ${m}`,S=Lh(S),c=yr(S),wr(S),new an(`${l} has unknown type ${c}`);_[$]=C}return _},Lb=(l,c,_)=>{var m=[];return l=l(m,_),m.length&&((x(),F)[c>>>2>>>0]=rr(m)),l},Pb={},Va=l=>{var c=Pb[l];return c===void 0?yr(l):c};function Ub(l,c,_){var[m,...$]=Db(l,c>>>0);c=m.ed.bind(m);var S=$.map(U=>U.dd.bind(U));l--;var C={toValue:qt};switch(l=S.map((U,W)=>{var fe=`argFromPtr${W}`;return C[fe]=U,`${fe}(args${W?"+"+8*W:""})`}),_){case 0:var B="toValue(handle)";break;case 2:B="new (toValue(handle))";break;case 3:B="";break;case 1:C.getStringOrSymbol=Va,B="toValue(handle)[getStringOrSymbol(methodName)]"}return B+=`(${l})`,m.Kd||(C.toReturnWire=c,C.emval_returnValue=Lb,B=`return emval_returnValue(toReturnWire, destructorsRef, ${B})`),B=`return function (handle, methodName, destructorsRef, args) {
  ${B}
  }`,_=new Function(Object.keys(C),B)(...Object.values(C)),B=`methodCaller<(${$.map(U=>U.name)}) => ${m.name}>`,Mb(Object.defineProperty(_,"name",{value:B}))}function Fb(l,c){return c>>>=0,(l=qt(l>>>0))==qt(c)}function Gb(l){return(l>>>=0)?(l=Va(l),rr(globalThis[l])):rr(globalThis)}function Vb(l){return l=Va(l>>>0),rr(t[l])}function Wb(l,c){return c>>>=0,l=qt(l>>>0),c=qt(c),rr(l[c])}function qb(l){9<(l>>>=0)&&(vi[l+1]+=1)}function bh(l,c,_,m,$){return Po[l>>>0](c>>>0,_>>>0,m>>>0,$>>>0)}function jb(l,c,_,m,$){return bh(l>>>0,c>>>0,_>>>0,m>>>0,$>>>0)}function Hb(){return rr([])}function Kb(l){l=qt(l>>>0);for(var c=Array(l.length),_=0;_<l.length;_++)c[_]=l[_];return rr(c)}function Xb(l){return rr(Va(l>>>0))}function Yb(){return rr({})}function Zb(l){for(var c=qt(l>>>=0);c.length;){var _=c.pop();c.pop()(_)}zo(l)}function Qb(l,c,_){c>>>=0,_>>>=0,l=qt(l>>>0),c=qt(c),_=qt(_),l[c]=_}function Jb(l,c){l=-9007199254740992>l||9007199254740992<l?NaN:Number(l),c>>>=0,l=new Date(1e3*l),(x(),R)[c>>>2>>>0]=l.getUTCSeconds(),(x(),R)[c+4>>>2>>>0]=l.getUTCMinutes(),(x(),R)[c+8>>>2>>>0]=l.getUTCHours(),(x(),R)[c+12>>>2>>>0]=l.getUTCDate(),(x(),R)[c+16>>>2>>>0]=l.getUTCMonth(),(x(),R)[c+20>>>2>>>0]=l.getUTCFullYear()-1900,(x(),R)[c+24>>>2>>>0]=l.getUTCDay(),l=(l.getTime()-Date.UTC(l.getUTCFullYear(),0,1,0,0,0,0))/864e5|0,(x(),R)[c+28>>>2>>>0]=l}var $h=l=>l%4==0&&(l%100!=0||l%400==0),xh=[0,31,60,91,121,152,182,213,244,274,305,335],Eh=[0,31,59,90,120,151,181,212,243,273,304,334];function e4(l,c){l=-9007199254740992>l||9007199254740992<l?NaN:Number(l),c>>>=0,l=new Date(1e3*l),(x(),R)[c>>>2>>>0]=l.getSeconds(),(x(),R)[c+4>>>2>>>0]=l.getMinutes(),(x(),R)[c+8>>>2>>>0]=l.getHours(),(x(),R)[c+12>>>2>>>0]=l.getDate(),(x(),R)[c+16>>>2>>>0]=l.getMonth(),(x(),R)[c+20>>>2>>>0]=l.getFullYear()-1900,(x(),R)[c+24>>>2>>>0]=l.getDay();var _=($h(l.getFullYear())?xh:Eh)[l.getMonth()]+l.getDate()-1|0;(x(),R)[c+28>>>2>>>0]=_,(x(),R)[c+36>>>2>>>0]=-60*l.getTimezoneOffset(),_=new Date(l.getFullYear(),6,1).getTimezoneOffset();var m=new Date(l.getFullYear(),0,1).getTimezoneOffset();l=0|(_!=m&&l.getTimezoneOffset()==Math.min(m,_)),(x(),R)[c+32>>>2>>>0]=l}function t4(l){l>>>=0;var c=new Date((x(),R)[l+20>>>2>>>0]+1900,(x(),R)[l+16>>>2>>>0],(x(),R)[l+12>>>2>>>0],(x(),R)[l+8>>>2>>>0],(x(),R)[l+4>>>2>>>0],(x(),R)[l>>>2>>>0],0),_=(x(),R)[l+32>>>2>>>0],m=c.getTimezoneOffset(),$=new Date(c.getFullYear(),6,1).getTimezoneOffset(),S=new Date(c.getFullYear(),0,1).getTimezoneOffset(),C=Math.min(S,$);return 0>_?(x(),R)[l+32>>>2>>>0]=+($!=S&&C==m):0<_!=(C==m)&&($=Math.max(S,$),c.setTime(c.getTime()+6e4*((0<_?C:$)-m))),(x(),R)[l+24>>>2>>>0]=c.getDay(),_=($h(c.getFullYear())?xh:Eh)[c.getMonth()]+c.getDate()-1|0,(x(),R)[l+28>>>2>>>0]=_,(x(),R)[l>>>2>>>0]=c.getSeconds(),(x(),R)[l+4>>>2>>>0]=c.getMinutes(),(x(),R)[l+8>>>2>>>0]=c.getHours(),(x(),R)[l+12>>>2>>>0]=c.getDate(),(x(),R)[l+16>>>2>>>0]=c.getMonth(),(x(),R)[l+20>>>2>>>0]=c.getYear(),l=c.getTime(),BigInt(isNaN(l)?-1:l/1e3)}function kh(l,c,_,m,$,S,C){return n?Ue(16,1,l,c,_,m,$,S,C):-52}function Th(l,c,_,m,$,S){if(n)return Ue(17,1,l,c,_,m,$,S)}var Vn={},r4=()=>performance.timeOrigin+performance.now();function Sh(l,c){if(n)return Ue(18,1,l,c);if(Vn[l]&&(clearTimeout(Vn[l].id),delete Vn[l]),!c)return 0;var _=setTimeout(()=>{delete Vn[l],Pa(()=>Vh(l,performance.timeOrigin+performance.now()))},c);return Vn[l]={id:_,me:c},0}function i4(l,c,_,m){l>>>=0,c>>>=0,_>>>=0,m>>>=0;var $=new Date().getFullYear(),S=new Date($,0,1).getTimezoneOffset();$=new Date($,6,1).getTimezoneOffset();var C=Math.max(S,$);(x(),F)[l>>>2>>>0]=60*C,(x(),R)[c>>>2>>>0]=+(S!=$),l=(c=B=>{var U=Math.abs(B);return`UTC${0<=B?"-":"+"}${String(Math.floor(U/60)).padStart(2,"0")}${String(U%60).padStart(2,"0")}`})(S),c=c($),$<S?(ri(l,_,17),ri(c,m,17)):(ri(l,m,17),ri(c,_,17))}var n4=()=>Date.now(),a4=1;function s4(l,c,_){if(_>>>=0,!(0<=l&&3>=l))return 28;if(l===0)l=Date.now();else{if(!a4)return 52;l=performance.timeOrigin+performance.now()}return l=Math.round(1e6*l),(x(),oe)[_>>>3>>>0]=BigInt(l),0}var Uo=[],Ih=(l,c)=>{Uo.length=0;for(var _;_=(x(),Y)[l++>>>0];){var m=_!=105;c+=(m&=_!=112)&&c%8?4:0,Uo.push(_==112?(x(),F)[c>>>2>>>0]:_==106?(x(),oe)[c>>>3>>>0]:_==105?(x(),R)[c>>>2>>>0]:(x(),we)[c>>>3>>>0]),c+=m?8:4}return Uo};function o4(l,c,_){return l>>>=0,c=Ih(c>>>0,_>>>0),Ko[l](...c)}function u4(l,c,_){return l>>>=0,c=Ih(c>>>0,_>>>0),Ko[l](...c)}var l4=()=>{};function d4(l,c){return I(it(l>>>0,c>>>0))}var c4=()=>{throw gr+=1,"unwind"};function h4(){return 4294901760}var p4=()=>navigator.hardwareConcurrency,bi={},Wa=l=>{var c;return(c=/\bwasm-function\[\d+\]:(0x[0-9a-f]+)/.exec(l))?+c[1]:(c=/:(\d+):\d+(?:\)|$)/.exec(l))?2147483648|+c[1]:0},Ah=l=>{for(var c of l)(l=Wa(c))&&(bi[l]=c)};function f4(){var l=Error().stack.toString().split(`
`);return l[0]=="Error"&&l.shift(),Ah(l),bi.sd=Wa(l[3]),bi.Ud=l,bi.sd}function qa(l){if(!(l=bi[l>>>0]))return 0;var c;if(c=/^\s+at .*\.wasm\.(.*) \(.*\)$/.exec(l))l=c[1];else if(c=/^\s+at (.*) \(.*\)$/.exec(l))l=c[1];else{if(!(c=/^(.+?)@/.exec(l)))return 0;l=c[1]}wr(qa.td??0),c=La(l)+1;var _=Wn(c);return _&&ri(l,_,c),qa.td=_,qa.td}function m4(l){l>>>=0;var c=(x(),Y).length;if(l<=c||4294901760<l)return!1;for(var _=1;4>=_;_*=2){var m=c*(1+.2/_);m=Math.min(m,l+100663296);e:{m=(Math.min(4294901760,65536*Math.ceil(Math.max(l,m)/65536))-ti.buffer.byteLength+65535)/65536|0;try{ti.grow(m),j();var $=1;break e}catch{}$=void 0}if($)return!0}return!1}function g4(l,c,_){if(l>>>=0,c>>>=0,bi.sd==l)var m=bi.Ud;else(m=Error().stack.toString().split(`
`))[0]=="Error"&&m.shift(),Ah(m);for(var $=3;m[$]&&Wa(m[$])!=l;)++$;for(l=0;l<_&&m[l+$];++l)(x(),R)[c+4*l>>>2>>>0]=Wa(m[l+$]);return l}var Fo,Go={},Ch=()=>{if(!Fo){var l,c={USER:"web_user",LOGNAME:"web_user",PATH:"/",PWD:"/",HOME:"/home/web_user",LANG:(globalThis.navigator?.language??"C").replace("-","_")+".UTF-8",_:"./this.program"};for(l in Go)Go[l]===void 0?delete c[l]:c[l]=Go[l];var _=[];for(l in c)_.push(`${l}=${c[l]}`);Fo=_}return Fo};function Oh(l,c){if(n)return Ue(19,1,l,c);l>>>=0,c>>>=0;var _,m=0,$=0;for(_ of Ch()){var S=c+m;(x(),F)[l+$>>>2>>>0]=S,m+=ri(_,S,1/0)+1,$+=4}return 0}function Rh(l,c){if(n)return Ue(20,1,l,c);l>>>=0,c>>>=0;var _=Ch();for(var m of((x(),F)[l>>>2>>>0]=_.length,l=0,_))l+=La(m)+1;return(x(),F)[c>>>2>>>0]=l,0}function zh(l){return n?Ue(21,1,l):52}function Bh(l,c,_,m,$){return n?Ue(22,1,l,c,_,m,$):52}function Nh(l,c,_,m){return n?Ue(23,1,l,c,_,m):52}function Mh(l,c,_,m){return n?Ue(24,1,l,c,_,m):70}var y4=[null,[],[]];function Dh(l,c,_,m){if(n)return Ue(25,1,l,c,_,m);c>>>=0,_>>>=0,m>>>=0;for(var $=0,S=0;S<_;S++){var C=(x(),F)[c>>>2>>>0],B=(x(),F)[c+4>>>2>>>0];c+=8;for(var U=0;U<B;U++){var W=l,fe=(x(),Y)[C+U>>>0],Ee=y4[W];fe===0||fe===10?((W===1?T:I)(eh(Ee)),Ee.length=0):Ee.push(fe)}$+=B}return(x(),F)[m>>>2>>>0]=$,0}function _4(l){return l>>>0}n||(function(){for(var l=t.numThreads-1;l--;)Hc();Jr.push(async()=>{var c=(async function(){if(!n)return Promise.all(ei.map(jc))})();Ye++,await c,--Ye==0&&Fe&&(c=Fe,Fe=null,c())})})(),n||(ti=new WebAssembly.Memory({initial:256,maximum:65536,shared:!0}),j()),t.wasmBinary&&(f=t.wasmBinary),t.stackSave=()=>ye(),t.stackRestore=l=>me(l),t.stackAlloc=l=>qo(l),t.setValue=function(l,c,_="i8"){switch(_.endsWith("*")&&(_="*"),_){case"i1":case"i8":(x(),te)[l>>>0]=c;break;case"i16":(x(),ie)[l>>>1>>>0]=c;break;case"i32":(x(),R)[l>>>2>>>0]=c;break;case"i64":(x(),oe)[l>>>3>>>0]=BigInt(c);break;case"float":(x(),P)[l>>>2>>>0]=c;break;case"double":(x(),we)[l>>>3>>>0]=c;break;case"*":(x(),F)[l>>>2>>>0]=c;break;default:Pe(`invalid type for setValue: ${_}`)}},t.getValue=function(l,c="i8"){switch(c.endsWith("*")&&(c="*"),c){case"i1":case"i8":return(x(),te)[l>>>0];case"i16":return(x(),ie)[l>>>1>>>0];case"i32":return(x(),R)[l>>>2>>>0];case"i64":return(x(),oe)[l>>>3>>>0];case"float":return(x(),P)[l>>>2>>>0];case"double":return(x(),we)[l>>>3>>>0];case"*":return(x(),F)[l>>>2>>>0];default:Pe(`invalid type for getValue: ${c}`)}},t.UTF8ToString=it,t.stringToUTF8=ri,t.lengthBytesUTF8=La;var Lh,Ph,ja,wr,Wn,Vo,Uh,Fh,Gh,Wo,Vh,Wh,_e,qn,qh,me,qo,ye,jh,jo,Hh,Kh,Xh,Ho,Yh,Zh,Qh,Jh,ep,tp,rp,ip,np,ap,sp,op,up,lp,dp,cp,hp,pp,fp,mp,gp,yp,_p,wp,vp,bp,$p,xp,Ep,kp,Tp,Sp,Ip,Ap,Cp,Op,Rp,zp,Bp,Np,Mp,Br,w4=[So,Gc,Yc,th,rh,ih,nh,ah,sh,oh,uh,lh,dh,ch,hh,ph,kh,Th,Sh,Oh,Rh,zh,Bh,Nh,Mh,Dh],Ko={1124124:(l,c,_,m,$)=>{if(t===void 0||!t.jd)return 1;if((l=it(Number(l>>>0))).startsWith("./")&&(l=l.substring(2)),!(l=t.jd.get(l)))return 2;if(c=Number(c>>>0),_=Number(_>>>0),m=Number(m>>>0),c+_>l.byteLength)return 3;try{let S=l.subarray(c,c+_);switch($){case 0:(x(),Y).set(S,m>>>0);break;case 1:t.ae?t.ae(m,S):t.Td(m,S);break;default:return 4}return 0}catch{return 4}},1124948:()=>typeof navigator<"u"&&navigator.de?1:0,1125020:(l,c,_)=>{t.Dd(l,(x(),Y).subarray(c>>>0,c+_>>>0))},1125084:()=>t.ce(),1125126:l=>{t.Cd(l)},1125163:()=>{t.Md()},1125194:()=>{t.Nd()},1125223:()=>{t.Rd()},1125248:l=>t.Ld(l),1125281:l=>t.Pd(l),1125313:(l,c,_)=>{t.rd(Number(l),Number(c),Number(_),!0)},1125376:(l,c,_)=>{t.rd(Number(l),Number(c),Number(_))},1125433:()=>typeof wasmOffsetConverter<"u",1125490:l=>{t.ic("Abs",l,void 0)},1125541:l=>{t.ic("Neg",l,void 0)},1125592:l=>{t.ic("Floor",l,void 0)},1125645:l=>{t.ic("Ceil",l,void 0)},1125697:l=>{t.ic("Reciprocal",l,void 0)},1125755:l=>{t.ic("Sqrt",l,void 0)},1125807:l=>{t.ic("Exp",l,void 0)},1125858:l=>{t.ic("Erf",l,void 0)},1125909:l=>{t.ic("Sigmoid",l,void 0)},1125964:(l,c,_)=>{t.ic("HardSigmoid",l,{alpha:c,beta:_})},1126043:l=>{t.ic("HardSwish",l,void 0)},1126100:l=>{t.ic("Log",l,void 0)},1126151:l=>{t.ic("Sin",l,void 0)},1126202:l=>{t.ic("Cos",l,void 0)},1126253:l=>{t.ic("Tan",l,void 0)},1126304:l=>{t.ic("Asin",l,void 0)},1126356:l=>{t.ic("Acos",l,void 0)},1126408:l=>{t.ic("Atan",l,void 0)},1126460:l=>{t.ic("Sinh",l,void 0)},1126512:l=>{t.ic("Cosh",l,void 0)},1126564:l=>{t.ic("Asinh",l,void 0)},1126617:l=>{t.ic("Acosh",l,void 0)},1126670:l=>{t.ic("Atanh",l,void 0)},1126723:l=>{t.ic("Tanh",l,void 0)},1126775:l=>{t.ic("Not",l,void 0)},1126826:(l,c,_)=>{t.ic("Clip",l,{min:c,max:_})},1126895:l=>{t.ic("Clip",l,void 0)},1126947:(l,c)=>{t.ic("Elu",l,{alpha:c})},1127005:l=>{t.ic("Gelu",l,void 0)},1127057:l=>{t.ic("Relu",l,void 0)},1127109:(l,c)=>{t.ic("LeakyRelu",l,{alpha:c})},1127173:(l,c)=>{t.ic("ThresholdedRelu",l,{alpha:c})},1127243:(l,c)=>{t.ic("Cast",l,{to:c})},1127301:l=>{t.ic("Add",l,void 0)},1127352:l=>{t.ic("Sub",l,void 0)},1127403:l=>{t.ic("Mul",l,void 0)},1127454:l=>{t.ic("Div",l,void 0)},1127505:l=>{t.ic("Pow",l,void 0)},1127556:l=>{t.ic("Equal",l,void 0)},1127609:l=>{t.ic("Greater",l,void 0)},1127664:l=>{t.ic("GreaterOrEqual",l,void 0)},1127726:l=>{t.ic("Less",l,void 0)},1127778:l=>{t.ic("LessOrEqual",l,void 0)},1127837:(l,c,_,m,$)=>{t.ic("ReduceMean",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1128012:(l,c,_,m,$)=>{t.ic("ReduceMax",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1128186:(l,c,_,m,$)=>{t.ic("ReduceMin",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1128360:(l,c,_,m,$)=>{t.ic("ReduceProd",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1128535:(l,c,_,m,$)=>{t.ic("ReduceSum",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1128709:(l,c,_,m,$)=>{t.ic("ReduceL1",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1128882:(l,c,_,m,$)=>{t.ic("ReduceL2",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1129055:(l,c,_,m,$)=>{t.ic("ReduceLogSum",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1129232:(l,c,_,m,$)=>{t.ic("ReduceSumSquare",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1129412:(l,c,_,m,$)=>{t.ic("ReduceLogSumExp",l,{keepDims:!!c,noopWithEmptyAxes:!!_,axes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1129592:l=>{t.ic("Where",l,void 0)},1129645:(l,c,_)=>{t.ic("Transpose",l,{perm:c?Array.from((x(),R).subarray(Number(c)>>>0,Number(_)>>>0)):[]})},1129769:(l,c,_,m)=>{t.ic("DepthToSpace",l,{blocksize:c,mode:it(_),format:m?"NHWC":"NCHW"})},1129902:(l,c,_,m)=>{t.ic("DepthToSpace",l,{blocksize:c,mode:it(_),format:m?"NHWC":"NCHW"})},1130035:(l,c,_,m)=>{t.ic("DFT",l,{axis:c,inverse:_,onesided:m})},1130127:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge,ni)=>{t.ic("ConvTranspose",l,{format:U?"NHWC":"NCHW",autoPad:c,dilations:[_],group:m,kernelShape:[$],pads:[S,C],strides:[B],wIsConst:()=>!!(x(),te)[W>>>0],outputPadding:fe?Array.from((x(),R).subarray(Number(fe)>>>0,Number(Ee)>>>0)):[],outputShape:Me?Array.from((x(),R).subarray(Number(Me)>>>0,Number(Ge)>>>0)):[],activation:it(ni)})},1130560:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge)=>{t.ic("ConvTranspose",l,{format:B?"NHWC":"NCHW",autoPad:c,dilations:Array.from((x(),R).subarray(Number(_)>>>0,(Number(_)>>>0)+2>>>0)),group:m,kernelShape:Array.from((x(),R).subarray(Number($)>>>0,(Number($)>>>0)+2>>>0)),pads:Array.from((x(),R).subarray(Number(S)>>>0,(Number(S)>>>0)+4>>>0)),strides:Array.from((x(),R).subarray(Number(C)>>>0,(Number(C)>>>0)+2>>>0)),wIsConst:()=>!!(x(),te)[U>>>0],outputPadding:W?Array.from((x(),R).subarray(Number(W)>>>0,Number(fe)>>>0)):[],outputShape:Ee?Array.from((x(),R).subarray(Number(Ee)>>>0,Number(Me)>>>0)):[],activation:it(Ge)})},1131221:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge,ni)=>{t.ic("ConvTranspose",l,{format:U?"NHWC":"NCHW",autoPad:c,dilations:[_],group:m,kernelShape:[$],pads:[S,C],strides:[B],wIsConst:()=>!!(x(),te)[W>>>0],outputPadding:fe?Array.from((x(),R).subarray(Number(fe)>>>0,Number(Ee)>>>0)):[],outputShape:Me?Array.from((x(),R).subarray(Number(Me)>>>0,Number(Ge)>>>0)):[],activation:it(ni)})},1131654:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge)=>{t.ic("ConvTranspose",l,{format:B?"NHWC":"NCHW",autoPad:c,dilations:Array.from((x(),R).subarray(Number(_)>>>0,(Number(_)>>>0)+2>>>0)),group:m,kernelShape:Array.from((x(),R).subarray(Number($)>>>0,(Number($)>>>0)+2>>>0)),pads:Array.from((x(),R).subarray(Number(S)>>>0,(Number(S)>>>0)+4>>>0)),strides:Array.from((x(),R).subarray(Number(C)>>>0,(Number(C)>>>0)+2>>>0)),wIsConst:()=>!!(x(),te)[U>>>0],outputPadding:W?Array.from((x(),R).subarray(Number(W)>>>0,Number(fe)>>>0)):[],outputShape:Ee?Array.from((x(),R).subarray(Number(Ee)>>>0,Number(Me)>>>0)):[],activation:it(Ge)})},1132315:(l,c)=>{t.ic("GlobalAveragePool",l,{format:c?"NHWC":"NCHW"})},1132406:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge)=>{t.ic("AveragePool",l,{format:Ge?"NHWC":"NCHW",auto_pad:c,ceil_mode:_,count_include_pad:m,storage_order:$,dilations:S?Array.from((x(),R).subarray(Number(S)>>>0,Number(C)>>>0)):[],kernel_shape:B?Array.from((x(),R).subarray(Number(B)>>>0,Number(U)>>>0)):[],pads:W?Array.from((x(),R).subarray(Number(W)>>>0,Number(fe)>>>0)):[],strides:Ee?Array.from((x(),R).subarray(Number(Ee)>>>0,Number(Me)>>>0)):[]})},1132885:(l,c)=>{t.ic("GlobalAveragePool",l,{format:c?"NHWC":"NCHW"})},1132976:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge)=>{t.ic("AveragePool",l,{format:Ge?"NHWC":"NCHW",auto_pad:c,ceil_mode:_,count_include_pad:m,storage_order:$,dilations:S?Array.from((x(),R).subarray(Number(S)>>>0,Number(C)>>>0)):[],kernel_shape:B?Array.from((x(),R).subarray(Number(B)>>>0,Number(U)>>>0)):[],pads:W?Array.from((x(),R).subarray(Number(W)>>>0,Number(fe)>>>0)):[],strides:Ee?Array.from((x(),R).subarray(Number(Ee)>>>0,Number(Me)>>>0)):[]})},1133455:(l,c)=>{t.ic("GlobalMaxPool",l,{format:c?"NHWC":"NCHW"})},1133542:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge)=>{t.ic("MaxPool",l,{format:Ge?"NHWC":"NCHW",auto_pad:c,ceil_mode:_,count_include_pad:m,storage_order:$,dilations:S?Array.from((x(),R).subarray(Number(S)>>>0,Number(C)>>>0)):[],kernel_shape:B?Array.from((x(),R).subarray(Number(B)>>>0,Number(U)>>>0)):[],pads:W?Array.from((x(),R).subarray(Number(W)>>>0,Number(fe)>>>0)):[],strides:Ee?Array.from((x(),R).subarray(Number(Ee)>>>0,Number(Me)>>>0)):[]})},1134017:(l,c)=>{t.ic("GlobalMaxPool",l,{format:c?"NHWC":"NCHW"})},1134104:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge)=>{t.ic("MaxPool",l,{format:Ge?"NHWC":"NCHW",auto_pad:c,ceil_mode:_,count_include_pad:m,storage_order:$,dilations:S?Array.from((x(),R).subarray(Number(S)>>>0,Number(C)>>>0)):[],kernel_shape:B?Array.from((x(),R).subarray(Number(B)>>>0,Number(U)>>>0)):[],pads:W?Array.from((x(),R).subarray(Number(W)>>>0,Number(fe)>>>0)):[],strides:Ee?Array.from((x(),R).subarray(Number(Ee)>>>0,Number(Me)>>>0)):[]})},1134579:(l,c,_,m,$)=>{t.ic("Gemm",l,{alpha:c,beta:_,transA:m,transB:$})},1134683:l=>{t.ic("MatMul",l,void 0)},1134737:(l,c,_,m)=>{t.ic("ArgMax",l,{keepDims:!!c,selectLastIndex:!!_,axis:m})},1134845:(l,c,_,m)=>{t.ic("ArgMin",l,{keepDims:!!c,selectLastIndex:!!_,axis:m})},1134953:(l,c)=>{t.ic("Softmax",l,{axis:c})},1135016:(l,c)=>{t.ic("Concat",l,{axis:c})},1135076:(l,c,_,m,$)=>{t.ic("Split",l,{axis:c,numOutputs:_,splitSizes:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1135232:l=>{t.ic("Expand",l,void 0)},1135286:(l,c)=>{t.ic("Gather",l,{axis:Number(c)})},1135357:(l,c)=>{t.ic("GatherElements",l,{axis:Number(c)})},1135436:(l,c)=>{t.ic("GatherND",l,{batch_dims:Number(c)})},1135515:(l,c,_,m,$,S,C,B,U,W,fe)=>{t.ic("Resize",l,{antialias:c,axes:_?Array.from((x(),R).subarray(Number(_)>>>0,Number(m)>>>0)):[],coordinateTransformMode:it($),cubicCoeffA:S,excludeOutside:C,extrapolationValue:B,keepAspectRatioPolicy:it(U),mode:it(W),nearestMode:it(fe)})},1135877:(l,c,_,m,$,S,C)=>{t.ic("Slice",l,{starts:c?Array.from((x(),R).subarray(Number(c)>>>0,Number(_)>>>0)):[],ends:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[],axes:S?Array.from((x(),R).subarray(Number(S)>>>0,Number(C)>>>0)):[]})},1136141:l=>{t.ic("Tile",l,void 0)},1136193:(l,c,_)=>{t.ic("InstanceNormalization",l,{epsilon:c,format:_?"NHWC":"NCHW"})},1136307:(l,c,_)=>{t.ic("InstanceNormalization",l,{epsilon:c,format:_?"NHWC":"NCHW"})},1136421:l=>{t.ic("Range",l,void 0)},1136474:(l,c)=>{t.ic("Einsum",l,{equation:it(c)})},1136555:(l,c,_,m,$)=>{t.ic("Pad",l,{mode:c,value:_,pads:m?Array.from((x(),R).subarray(Number(m)>>>0,Number($)>>>0)):[]})},1136698:(l,c,_,m,$,S)=>{t.ic("BatchNormalization",l,{epsilon:c,momentum:_,spatial:!!$,trainingMode:!!m,format:S?"NHWC":"NCHW"})},1136867:(l,c,_,m,$,S)=>{t.ic("BatchNormalization",l,{epsilon:c,momentum:_,spatial:!!$,trainingMode:!!m,format:S?"NHWC":"NCHW"})},1137036:(l,c,_)=>{t.ic("CumSum",l,{exclusive:Number(c),reverse:Number(_)})},1137133:(l,c,_)=>{t.ic("DequantizeLinear",l,{axis:c,blockSize:_})},1137223:(l,c,_,m,$)=>{t.ic("GridSample",l,{align_corners:c,mode:it(_),padding_mode:it(m),format:$?"NHWC":"NCHW"})},1137393:(l,c,_,m,$)=>{t.ic("GridSample",l,{align_corners:c,mode:it(_),padding_mode:it(m),format:$?"NHWC":"NCHW"})},1137563:(l,c)=>{t.ic("ScatterND",l,{reduction:it(c)})},1137648:(l,c,_,m,$,S,C,B,U)=>{t.ic("Attention",l,{numHeads:c,isUnidirectional:_,maskFilterValue:m,scale:$,doRotary:S,qkvHiddenSizes:C?Array.from((x(),R).subarray(Number(B)>>>0,Number(B)+C>>>0)):[],pastPresentShareBuffer:!!U})},1137920:l=>{t.ic("BiasAdd",l,void 0)},1137975:l=>{t.ic("BiasSplitGelu",l,void 0)},1138036:l=>{t.ic("FastGelu",l,void 0)},1138092:(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge,ni,Xo)=>{t.ic("Conv",l,{format:Ee?"NHWC":"NCHW",auto_pad:c,dilations:_?Array.from((x(),R).subarray(Number(_)>>>0,Number(m)>>>0)):[],group:$,kernel_shape:S?Array.from((x(),R).subarray(Number(S)>>>0,Number(C)>>>0)):[],pads:B?Array.from((x(),R).subarray(Number(B)>>>0,Number(U)>>>0)):[],strides:W?Array.from((x(),R).subarray(Number(W)>>>0,Number(fe)>>>0)):[],w_is_const:()=>!!(x(),te)[Number(Me)>>>0],activation:it(Ge),activation_params:ni?Array.from((x(),P).subarray(Number(ni)>>>0,Number(Xo)>>>0)):[]})},1138676:l=>{t.ic("Gelu",l,void 0)},1138728:(l,c,_,m,$,S,C,B,U)=>{t.ic("GroupQueryAttention",l,{numHeads:c,kvNumHeads:_,scale:m,softcap:$,doRotary:S,rotaryInterleaved:C,smoothSoftmax:B,localWindowSize:U})},1138945:(l,c,_,m)=>{t.ic("LayerNormalization",l,{axis:c,epsilon:_,simplified:!!m})},1139056:(l,c,_,m)=>{t.ic("LayerNormalization",l,{axis:c,epsilon:_,simplified:!!m})},1139167:(l,c,_,m,$,S)=>{t.ic("MatMulNBits",l,{k:c,n:_,accuracyLevel:m,bits:$,blockSize:S})},1139294:(l,c,_,m,$,S)=>{t.ic("MultiHeadAttention",l,{numHeads:c,isUnidirectional:_,maskFilterValue:m,scale:$,doRotary:S})},1139453:(l,c)=>{t.ic("QuickGelu",l,{alpha:c})},1139517:(l,c,_,m,$)=>{t.ic("RotaryEmbedding",l,{interleaved:!!c,numHeads:_,rotaryEmbeddingDim:m,scale:$})},1139656:(l,c,_)=>{t.ic("SkipLayerNormalization",l,{epsilon:c,simplified:!!_})},1139758:(l,c,_)=>{t.ic("SkipLayerNormalization",l,{epsilon:c,simplified:!!_})},1139860:(l,c,_,m)=>{t.ic("GatherBlockQuantized",l,{gatherAxis:c,quantizeAxis:_,blockSize:m})},1139981:l=>{t.Qd(l)},1140015:(l,c)=>t.Sd(Number(l),Number(c),t.hd.Vd,t.hd.errors)};function v4(l,c,_){return vh(async()=>{await t.Od(Number(l),Number(c),Number(_))})}function b4(){return typeof wasmOffsetConverter<"u"}function $4(l,c,_,m){var $=ye();try{return np(l,c,_,m)}catch(S){if(me($),S!==S+0)throw S;_e(1,0)}}function x4(l,c,_){var m=ye();try{return rp(l,c,_)}catch($){if(me(m),$!==$+0)throw $;_e(1,0)}}function E4(l){var c=ye();try{ep(l)}catch(_){if(me(c),_!==_+0)throw _;_e(1,0)}}function k4(l,c){var _=ye();try{return Ho(l,c)}catch(m){if(me(_),m!==m+0)throw m;_e(1,0)}}function T4(l,c,_){var m=ye();try{Xh(l,c,_)}catch($){if(me(m),$!==$+0)throw $;_e(1,0)}}function S4(l,c,_,m){var $=ye();try{return lp(l,c,_,m)}catch(S){if(me($),S!==S+0)throw S;_e(1,0)}}function I4(l,c){var _=ye();try{ap(l,c)}catch(m){if(me(_),m!==m+0)throw m;_e(1,0)}}function A4(l,c,_,m,$,S,C){var B=ye();try{return ip(l,c,_,m,$,S,C)}catch(U){if(me(B),U!==U+0)throw U;_e(1,0)}}function C4(l,c,_,m,$,S){var C=ye();try{Yh(l,c,_,m,$,S)}catch(B){if(me(C),B!==B+0)throw B;_e(1,0)}}function O4(l,c,_,m){var $=ye();try{Qh(l,c,_,m)}catch(S){if(me($),S!==S+0)throw S;_e(1,0)}}function R4(l,c,_,m,$){var S=ye();try{tp(l,c,_,m,$)}catch(C){if(me(S),C!==C+0)throw C;_e(1,0)}}function z4(l,c,_,m,$,S,C){var B=ye();try{op(l,c,_,m,$,S,C)}catch(U){if(me(B),U!==U+0)throw U;_e(1,0)}}function B4(l,c,_,m,$,S,C){var B=ye();try{up(l,c,_,m,$,S,C)}catch(U){if(me(B),U!==U+0)throw U;_e(1,0)}}function N4(l,c,_,m,$,S,C,B){var U=ye();try{pp(l,c,_,m,$,S,C,B)}catch(W){if(me(U),W!==W+0)throw W;_e(1,0)}}function M4(l,c,_,m,$){var S=ye();try{return sp(l,c,_,m,$)}catch(C){if(me(S),C!==C+0)throw C;_e(1,0)}}function D4(l,c,_){var m=ye();try{return Jh(l,c,_)}catch($){if(me(m),$!==$+0)throw $;_e(1,0)}}function L4(l,c,_,m,$,S,C,B){var U=ye();try{fp(l,c,_,m,$,S,C,B)}catch(W){if(me(U),W!==W+0)throw W;_e(1,0)}}function P4(l,c,_,m,$,S,C,B,U,W,fe,Ee){var Me=ye();try{dp(l,c,_,m,$,S,C,B,U,W,fe,Ee)}catch(Ge){if(me(Me),Ge!==Ge+0)throw Ge;_e(1,0)}}function U4(l,c,_){var m=ye();try{return mp(l,c,_)}catch($){if(me(m),$!==$+0)throw $;return _e(1,0),0n}}function F4(l,c,_,m,$,S,C,B,U){var W=ye();try{Zh(l,c,_,m,$,S,C,B,U)}catch(fe){if(me(W),fe!==fe+0)throw fe;_e(1,0)}}function G4(l){var c=ye();try{return gp(l)}catch(_){if(me(c),_!==_+0)throw _;_e(1,0)}}function V4(l,c){var _=ye();try{return Op(l,c)}catch(m){if(me(_),m!==m+0)throw m;return _e(1,0),0n}}function W4(l,c,_,m){var $=ye();try{return yp(l,c,_,m)}catch(S){if(me($),S!==S+0)throw S;_e(1,0)}}function q4(l,c,_,m,$,S,C){var B=ye();try{Rp(l,c,_,m,$,S,C)}catch(U){if(me(B),U!==U+0)throw U;_e(1,0)}}function j4(l){var c=ye();try{return _p(l)}catch(_){if(me(c),_!==_+0)throw _;return _e(1,0),0n}}function H4(l,c,_,m,$){var S=ye();try{return Ep(l,c,_,m,$)}catch(C){if(me(S),C!==C+0)throw C;_e(1,0)}}function K4(l,c,_,m,$,S){var C=ye();try{return kp(l,c,_,m,$,S)}catch(B){if(me(C),B!==B+0)throw B;_e(1,0)}}function X4(l,c,_,m,$,S){var C=ye();try{return cp(l,c,_,m,$,S)}catch(B){if(me(C),B!==B+0)throw B;_e(1,0)}}function Y4(l,c,_,m,$,S){var C=ye();try{return Tp(l,c,_,m,$,S)}catch(B){if(me(C),B!==B+0)throw B;_e(1,0)}}function Z4(l,c,_,m,$,S,C,B){var U=ye();try{return hp(l,c,_,m,$,S,C,B)}catch(W){if(me(U),W!==W+0)throw W;_e(1,0)}}function Q4(l,c,_,m,$){var S=ye();try{return Sp(l,c,_,m,$)}catch(C){if(me(S),C!==C+0)throw C;return _e(1,0),0n}}function J4(l,c,_,m){var $=ye();try{return Ip(l,c,_,m)}catch(S){if(me($),S!==S+0)throw S;_e(1,0)}}function e$(l,c,_,m){var $=ye();try{return Ap(l,c,_,m)}catch(S){if(me($),S!==S+0)throw S;_e(1,0)}}function t$(l,c,_,m,$,S,C,B,U,W,fe,Ee){var Me=ye();try{return Cp(l,c,_,m,$,S,C,B,U,W,fe,Ee)}catch(Ge){if(me(Me),Ge!==Ge+0)throw Ge;_e(1,0)}}function r$(l,c,_,m,$,S,C,B,U,W,fe){var Ee=ye();try{$p(l,c,_,m,$,S,C,B,U,W,fe)}catch(Me){if(me(Ee),Me!==Me+0)throw Me;_e(1,0)}}function i$(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge,ni,Xo){var o$=ye();try{xp(l,c,_,m,$,S,C,B,U,W,fe,Ee,Me,Ge,ni,Xo)}catch(Yo){if(me(o$),Yo!==Yo+0)throw Yo;_e(1,0)}}function n$(l,c,_){var m=ye();try{return wp(l,c,_)}catch($){if(me(m),$!==$+0)throw $;_e(1,0)}}function a$(l,c,_){var m=ye();try{return vp(l,c,_)}catch($){if(me(m),$!==$+0)throw $;_e(1,0)}}function s$(l,c,_,m){var $=ye();try{bp(l,c,_,m)}catch(S){if(me($),S!==S+0)throw S;_e(1,0)}}function Ha(){if(0<Ye)Fe=Ha;else if(n)b?.(t),K();else{for(var l=Jr;0<l.length;)l.shift()(t);0<Ye?Fe=Ha:(t.calledRun=!0,A||(K(),b?.(t)))}}return n||(Br=await yt(),Ha()),t.PTR_SIZE=4,H?t:new Promise((l,c)=>{b=l,E=c})}var b3,m0,WE=M(()=>{"use strict";b3=f0,m0=globalThis.self?.name?.startsWith("em-pthread"),m0&&f0()}),Vl,Pd,g0,Pt,$3,Zs,y0,_0,Wl,w0,ql,x3,jl,E3,sc=M(()=>{"use strict";ac(),Vl=typeof location>"u"?void 0:location.origin,Pd=mr.url>"file:"&&mr.url<"file;",g0=()=>{if(Pd){let e=URL;return new URL(new e("ort.bundle.min.mjs",mr.url).href,Vl).href}return mr.url},Pt=g0(),$3=()=>{if(Pt&&!Pt.startsWith("blob:"))return Pt.substring(0,Pt.lastIndexOf("/")+1)},Zs=(e,t)=>{try{let r=t??Pt;return(r?new URL(e,r):new URL(e)).origin===Vl}catch{return!1}},y0=(e,t)=>{let r=t??Pt;try{return(r?new URL(e,r):new URL(e)).href}catch{return}},_0=(e,t)=>`${t??"./"}${e}`,Wl=async e=>{let t=await(await fetch(e,{credentials:"same-origin"})).blob();return URL.createObjectURL(t)},w0=async e=>(await import(e)).default,ql=(VE(),za(_3)).default,x3=async()=>{if(!Pt)throw new Error("Failed to load proxy worker: cannot determine the script source URL.");if(Zs(Pt))return[void 0,ql()];let e=await Wl(Pt);return[e,ql(e)]},jl=(WE(),za(v3)).default,E3=async(e,t,r,i)=>{let n=jl&&!(e||t);if(n)if(Pt)n=Zs(Pt)||i&&!r;else if(i&&!r)n=!0;else throw new Error("cannot determine the script source URL.");if(n)return[void 0,jl];{let a="ort-wasm-simd-threaded.jsep.mjs",s=e??y0(a,t),o=r&&s&&!Zs(s,t),u=o?await Wl(s):s??_0(a,t);return[o?u:void 0,await w0(u)]}}}),Hl,Qs,_a,Kl,v0,b0,$0,oc,Ae,tn=M(()=>{"use strict";sc(),Qs=!1,_a=!1,Kl=!1,v0=()=>{if(typeof SharedArrayBuffer>"u")return!1;try{return typeof MessageChannel<"u"&&new MessageChannel().port1.postMessage(new SharedArrayBuffer(1)),WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,5,4,1,3,1,1,10,11,1,9,0,65,0,254,16,2,0,26,11]))}catch{return!1}},b0=()=>{try{return WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,10,30,1,28,0,65,0,253,15,253,12,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,253,186,1,26,11]))}catch{return!1}},$0=()=>{try{return WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,19,1,17,0,65,1,253,15,65,2,253,15,65,3,253,15,253,147,2,11]))}catch{return!1}},oc=async e=>{if(Qs)return Promise.resolve();if(_a)throw new Error("multiple calls to 'initializeWebAssembly()' detected.");if(Kl)throw new Error("previous call to 'initializeWebAssembly()' failed.");_a=!0;let t=e.initTimeout,r=e.numThreads;if(e.simd!==!1){if(e.simd==="relaxed"){if(!$0())throw new Error("Relaxed WebAssembly SIMD is not supported in the current environment.")}else if(!b0())throw new Error("WebAssembly SIMD is not supported in the current environment.")}let i=v0();r>1&&!i&&(typeof self<"u"&&!self.crossOriginIsolated&&console.warn("env.wasm.numThreads is set to "+r+", but this will not work unless you enable crossOriginIsolated mode. See https://web.dev/cross-origin-isolation-guide/ for more info."),console.warn("WebAssembly multi-threading is not supported in the current environment. Falling back to single-threading."),e.numThreads=r=1);let n=e.wasmPaths,a=typeof n=="string"?n:void 0,s=n?.mjs,o=s?.href??s,u=n?.wasm,d=u?.href??u,h=e.wasmBinary,[p,f]=await E3(o,a,r>1,!!h||!!d),g=!1,y=[];if(t>0&&y.push(new Promise(b=>{setTimeout(()=>{g=!0,b()},t)})),y.push(new Promise((b,E)=>{let v={numThreads:r};if(h)v.wasmBinary=h,v.locateFile=w=>w;else if(d||a)v.locateFile=w=>d??a+w;else if(o&&o.indexOf("blob:")!==0)v.locateFile=w=>new URL(w,o).href;else if(p){let w=$3();w&&(v.locateFile=k=>w+k)}f(v).then(w=>{_a=!1,Qs=!0,Hl=w,b(),p&&URL.revokeObjectURL(p)},w=>{_a=!1,Kl=!0,E(w)})})),await Promise.race(y),g)throw new Error(`WebAssembly backend initializing failed due to timeout: ${t}ms`)},Ae=()=>{if(Qs&&Hl)return Hl;throw new Error("WebAssembly is not initialized yet.")}}),fr,fo,Se,uc=M(()=>{"use strict";tn(),fr=(e,t)=>{let r=Ae(),i=r.lengthBytesUTF8(e)+1,n=r._malloc(i);return r.stringToUTF8(e,n,i),t.push(n),n},fo=(e,t,r,i)=>{if(typeof e=="object"&&e!==null){if(r.has(e))throw new Error("Circular reference in options");r.add(e)}Object.entries(e).forEach(([n,a])=>{let s=t?t+n:n;if(typeof a=="object")fo(a,s+".",r,i);else if(typeof a=="string"||typeof a=="number")i(s,a.toString());else if(typeof a=="boolean")i(s,a?"1":"0");else throw new Error(`Can't handle extra config type: ${typeof a}`)})},Se=e=>{let t=Ae(),r=t.stackSave();try{let i=t.PTR_SIZE,n=t.stackAlloc(2*i);t._OrtGetLastError(n,n+i);let a=Number(t.getValue(n,i===4?"i32":"i64")),s=t.getValue(n+i,"*"),o=s?t.UTF8ToString(s):"";throw new Error(`${e} ERROR_CODE: ${a}, ERROR_MESSAGE: ${o}`)}finally{t.stackRestore(r)}}}),k3,qE=M(()=>{"use strict";tn(),uc(),k3=(e,t)=>{let r=Ae(),i=0,n=[],a=e||{};try{if(e?.logSeverityLevel===void 0)a.logSeverityLevel=2;else if(typeof e.logSeverityLevel!="number"||!Number.isInteger(e.logSeverityLevel)||e.logSeverityLevel<0||e.logSeverityLevel>4)throw new Error(`log severity level is not valid: ${e.logSeverityLevel}`);if(e?.logVerbosityLevel===void 0)a.logVerbosityLevel=0;else if(typeof e.logVerbosityLevel!="number"||!Number.isInteger(e.logVerbosityLevel))throw new Error(`log verbosity level is not valid: ${e.logVerbosityLevel}`);e?.terminate===void 0&&(a.terminate=!1);let s=0;e?.tag!==void 0&&(s=fr(e.tag,n)),i=r._OrtCreateRunOptions(a.logSeverityLevel,a.logVerbosityLevel,!!a.terminate,s),i===0&&Se("Can't create run options."),e?.extra!==void 0&&fo(e.extra,"",new WeakSet,(o,u)=>{let d=fr(o,n),h=fr(u,n);r._OrtAddRunConfigEntry(i,d,h)!==0&&Se(`Can't set a run config entry: ${o} - ${u}.`)});for(let o of t)r._OrtRunOptionsAddActiveLoraAdapter(i,o)!==0&&Se("Can't add an active LoRA adapter.");return[i,n]}catch(s){throw i!==0&&r._OrtReleaseRunOptions(i),n.forEach(o=>r._free(o)),s}}}),x0,E0,k0,Fi,T0,T3,jE=M(()=>{"use strict";tn(),uc(),x0=e=>{switch(e){case"disabled":return 0;case"basic":return 1;case"extended":return 2;case"layout":return 3;case"all":return 99;default:throw new Error(`unsupported graph optimization level: ${e}`)}},E0=e=>{switch(e){case"sequential":return 0;case"parallel":return 1;default:throw new Error(`unsupported execution mode: ${e}`)}},k0=e=>{e.extra||(e.extra={}),e.extra.session||(e.extra.session={});let t=e.extra.session;t.use_ort_model_bytes_directly||(t.use_ort_model_bytes_directly="1"),e.executionProviders&&e.executionProviders.some(r=>(typeof r=="string"?r:r.name)==="webgpu")&&(e.enableMemPattern=!1)},Fi=(e,t,r,i)=>{let n=fr(t,i),a=fr(r,i);Ae()._OrtAddSessionConfigEntry(e,n,a)!==0&&Se(`Can't set a session config entry: ${t} - ${r}.`)},T0=async(e,t,r)=>{let i=t.executionProviders;for(let n of i){let a=typeof n=="string"?n:n.name,s=[],o;switch(a){case"webnn":if(a="WEBNN",Fi(e,"session.disable_quant_qdq","1",r),Fi(e,"session.disable_qdq_constant_folding","1",r),typeof n!="string"){let f=n?.deviceType;f&&Fi(e,"deviceType",f,r)}break;case"webgpu":if(a="JS",typeof n!="string"){let f=n;if(f?.preferredLayout){if(f.preferredLayout!=="NCHW"&&f.preferredLayout!=="NHWC")throw new Error(`preferredLayout must be either 'NCHW' or 'NHWC': ${f.preferredLayout}`);Fi(e,"preferredLayout",f.preferredLayout,r)}}break;case"wasm":case"cpu":continue;default:throw new Error(`not supported execution provider: ${a}`)}let u=s.length,d=0,h=0;if(u>0){d=Ae()._malloc(u*Ae().PTR_SIZE),r.push(d),h=Ae()._malloc(u*Ae().PTR_SIZE),r.push(h);for(let f=0;f<u;f++)Ae().setValue(d+f*Ae().PTR_SIZE,s[f][0],"*"),Ae().setValue(h+f*Ae().PTR_SIZE,s[f][1],"*")}let p;if(o!==void 0){let f=Ae()._malloc(Ae().PTR_SIZE);r.push(f),Ae().setValue(f,o[0],"*"),p=await Ae()._OrtAppendExecutionProviderV2(e,f,1,d,h,u)}else{let f=fr(a,r);p=await Ae()._OrtAppendExecutionProvider(e,f,d,h,u)}p!==0&&Se(`Can't append execution provider: ${a}.`)}},T3=async e=>{let t=Ae(),r=0,i=[],n=e||{};k0(n);try{let a=x0(n.graphOptimizationLevel??"all"),s=E0(n.executionMode??"sequential"),o=typeof n.logId=="string"?fr(n.logId,i):0,u=n.logSeverityLevel??2;if(!Number.isInteger(u)||u<0||u>4)throw new Error(`log severity level is not valid: ${u}`);let d=n.logVerbosityLevel??0;if(!Number.isInteger(d)||d<0||d>4)throw new Error(`log verbosity level is not valid: ${d}`);let h=typeof n.optimizedModelFilePath=="string"?fr(n.optimizedModelFilePath,i):0;if(r=t._OrtCreateSessionOptions(a,!!n.enableCpuMemArena,!!n.enableMemPattern,s,!!n.enableProfiling,0,o,u,d,h),r===0&&Se("Can't create session options."),n.executionProviders&&await T0(r,n,i),n.enableGraphCapture!==void 0){if(typeof n.enableGraphCapture!="boolean")throw new Error(`enableGraphCapture must be a boolean value: ${n.enableGraphCapture}`);Fi(r,"enableGraphCapture",n.enableGraphCapture.toString(),i)}if(n.freeDimensionOverrides)for(let[p,f]of Object.entries(n.freeDimensionOverrides)){if(typeof p!="string")throw new Error(`free dimension override name must be a string: ${p}`);if(typeof f!="number"||!Number.isInteger(f)||f<0)throw new Error(`free dimension override value must be a non-negative integer: ${f}`);let g=fr(p,i);t._OrtAddFreeDimensionOverride(r,g,f)!==0&&Se(`Can't set a free dimension override: ${p} - ${f}.`)}return n.extra!==void 0&&fo(n.extra,"",new WeakSet,(p,f)=>{Fi(r,p,f,i)}),[r,i]}catch(a){throw r!==0&&t._OrtReleaseSessionOptions(r)!==0&&Se("Can't release session options."),i.forEach(s=>t._free(s)),a}}}),Ki,Zr,Xi,$o,mo,lc,dc,Ud,le=M(()=>{"use strict";Ki=e=>{switch(e){case"int8":return 3;case"uint8":return 2;case"bool":return 9;case"int16":return 5;case"uint16":return 4;case"int32":return 6;case"uint32":return 12;case"float16":return 10;case"float32":return 1;case"float64":return 11;case"string":return 8;case"int64":return 7;case"uint64":return 13;case"int4":return 22;case"uint4":return 21;default:throw new Error(`unsupported data type: ${e}`)}},Zr=e=>{switch(e){case 3:return"int8";case 2:return"uint8";case 9:return"bool";case 5:return"int16";case 4:return"uint16";case 6:return"int32";case 12:return"uint32";case 10:return"float16";case 1:return"float32";case 11:return"float64";case 8:return"string";case 7:return"int64";case 13:return"uint64";case 22:return"int4";case 21:return"uint4";default:throw new Error(`unsupported data type: ${e}`)}},Xi=(e,t)=>{let r=[-1,4,1,1,2,2,4,8,-1,1,2,8,4,8,-1,-1,-1,-1,-1,-1,-1,.5,.5][e],i=typeof t=="number"?t:t.reduce((n,a)=>n*a,1);return r>0?Math.ceil(i*r):void 0},$o=e=>{switch(e){case"float16":return typeof Float16Array<"u"?Float16Array:Uint16Array;case"float32":return Float32Array;case"uint8":return Uint8Array;case"int8":return Int8Array;case"uint16":return Uint16Array;case"int16":return Int16Array;case"int32":return Int32Array;case"bool":return Uint8Array;case"float64":return Float64Array;case"uint32":return Uint32Array;case"int64":return BigInt64Array;case"uint64":return BigUint64Array;default:throw new Error(`unsupported type: ${e}`)}},mo=e=>{switch(e){case"verbose":return 0;case"info":return 1;case"warning":return 2;case"error":return 3;case"fatal":return 4;default:throw new Error(`unsupported logging level: ${e}`)}},lc=e=>e==="float32"||e==="float16"||e==="int32"||e==="int64"||e==="uint32"||e==="uint8"||e==="bool"||e==="uint4"||e==="int4",dc=e=>e==="float32"||e==="float16"||e==="int32"||e==="int64"||e==="uint32"||e==="uint64"||e==="int8"||e==="uint8"||e==="bool"||e==="uint4"||e==="int4",Ud=e=>{switch(e){case"none":return 0;case"cpu":return 1;case"cpu-pinned":return 2;case"texture":return 3;case"gpu-buffer":return 4;case"ml-tensor":return 5;default:throw new Error(`unsupported data location: ${e}`)}}}),xo,cc=M(()=>{"use strict";ac(),xo=async e=>{if(typeof e=="string"){let t=await fetch(e);if(!t.ok)throw new Error(`failed to load external data file: ${e}`);let r=t.headers.get("Content-Length"),i=r?parseInt(r,10):0;if(i<1073741824)return new Uint8Array(await t.arrayBuffer());{if(!t.body)throw new Error(`failed to load external data file: ${e}, no response body.`);let n=t.body.getReader(),a;try{a=new ArrayBuffer(i)}catch(o){if(o instanceof RangeError){let u=Math.ceil(i/65536);a=new WebAssembly.Memory({initial:u,maximum:u}).buffer}else throw o}let s=0;for(;;){let{done:o,value:u}=await n.read();if(o)break;let d=u.byteLength;new Uint8Array(a,s,d).set(u),s+=d}return new Uint8Array(a,0,i)}}else return e instanceof Blob?new Uint8Array(await e.arrayBuffer()):e instanceof Uint8Array?e:new Uint8Array(e)}}),S0,I0,A0,C0,hc,O0,xe,Qr=M(()=>{"use strict";le(),S0=["V","I","W","E","F"],I0=(e,t)=>{console.log(`[${S0[e]},${new Date().toISOString()}]${t}`)},hc=(e,t)=>{A0=e,C0=t},O0=(e,t)=>{let r=mo(e),i=mo(A0);r>=i&&I0(r,typeof t=="function"?t():t)},xe=(...e)=>{C0&&O0(...e)}}),R0,Dn,z,go,S3,I3,A3,he=M(()=>{"use strict";R0=class{static calcMatMulShape(e,t){return e[1]!==t[0]?void 0:[e[0],t[1]]}},Dn=class{static calcShape(e,t,r=!1){let i=e.length,n=t.length;if(i===0)return t;if(n===0)return e;let a=Math.max(e.length,t.length),s=new Array(a);if(r){if(i<2||n<2)return;let o=R0.calcMatMulShape([e[i-2],e[i-1]],[t[n-2],t[n-1]]);if(o===void 0)return;[s[a-2],s[a-1]]=o}for(let o=r?3:1;o<=a;o++){let u=i-o<0?1:e[i-o],d=n-o<0?1:t[n-o];if(u!==d&&u>1&&d>1)return;let h=Math.max(u,d);if(u&&d)s[a-o]=Math.max(u,d);else{if(h>1)return;s[a-o]=0}}return s}static isValidBroadcast(e,t){let r=e.length,i=t.length;if(r>i)return!1;for(let n=1;n<=r;n++)if(e[r-n]!==1&&e[r-n]!==t[i-n])return!1;return!0}},z=class co{static size(t){return co.getSizeFromDimensionRange(t,0,t.length)}static convertShape(t,r=4){let i=t.length;if(i===0)return[];let n=new Array(i),a=i-1;for(;a>=0;){if(t[a]%r===0){n[a]=t[a]/r;break}if(r%t[a]!==0)throw new Error("cannot convert shape");n[a]=1,r/=t[a],a--}for(a--;a>=0;a--)n[a]=t[a];return n}static sizeFromDimension(t,r){if(r<0||r>t.length)throw new Error(`invalid dimension of ${r} for sizeFromDimension as Tensor has ${t.length} dimensions.`);return co.getSizeFromDimensionRange(t,r,t.length)}static sizeToDimension(t,r){if(r<0||r>t.length)throw new Error(`invalid dimension of ${r} for sizeToDimension as Tensor has ${t.length} dimensions.`);return co.getSizeFromDimensionRange(t,0,r)}static getSizeFromDimensionRange(t,r,i){let n=1;for(let a=r;a<i;a++){if(t[a]<0)throw new Error("cannot get valid size from specified dimension range. Most likely the range contains negative values in them.");n*=Number(t[a])}return n}static computeStrides(t){let r=t.length;if(r===0)return[];if(r===1)return[1];let i=new Array(r);i[r-1]=1,i[r-2]=t[r-1];for(let n=r-3;n>=0;--n)i[n]=i[n+1]*t[n+1];return i}static normalizeAxis(t,r){if(t<-r&&t>=r)throw new Error("unsupported axis for this operation.");return t<0?t+r:t}static normalizeAxes(t,r){return t.map(i=>this.normalizeAxis(i,r??t.length))}static sortBasedOnPerm(t,r){return r?r.map(i=>t[i]):t.slice().reverse()}static padShape(t,r){let i=t.length;return t.map((n,a)=>n+r[a]+r[a+i])}static areEqual(t,r){return t.length!==r.length?!1:t.every((i,n)=>i===r[n])}},go=class gi{static adjustPoolAttributes(t,r,i,n,a,s){if(!t&&i.length!==r.length-2)throw new Error("length of specified kernel shapes should be 2 less than length of input dimensions");if(t)for(let o=0;o<r.length-2;o++)o>=i.length?i.push(r[o+2]):i[o]=r[o+2];for(let o=0;o<i.length;o++)if(o<n.length){if(n[o]<0)throw new Error("strides should be greater than or equal to 1")}else n.push(1);for(let o=0;o<i.length;o++)if(o<a.length){if(a[o]<0)throw new Error("dilations should be greater than or equal to 1")}else a.push(1);for(let o=0;o<i.length*2;o++)if(o<s.length){if(s[o]<0)throw new Error("pad should be greater than or equal to 1")}else s.push(0);for(let o=0;o<i.length;o++){if(i[o]<=0)throw new Error("kernel shapes need to be greater than 0");if(s[o]>=i[o]||s[o+i.length]>=i[o])throw new Error("pads should be smaller than kernel")}}static adjustPadsBasedOnAutoPad(t,r,i,n,a,s,o){if(o){if(a.length!==2*(t.length-2))throw new Error("length of pads should be twice the length of data dimensions");if(r.length!==t.length-2)throw new Error("length of strides should be the length of data dimensions");if(n.length!==t.length-2)throw new Error("length of kernel shapes should be the length of data dimensions");for(let u=0;u<t.length-2;u++)gi.adjustPadAndReturnShape(t[u+(s?1:2)],r[u],i[u],n[u],a,u,u+t.length-2,o)}}static computePoolOutputShape(t,r,i,n,a,s,o,u=0){if(r.length<=0)throw new Error("input shape must be of size greater than 0");let d=[r[0],r[1]];return gi.computeShapeHelper(t,r,d,i,n,a,s,o,u),d}static computeConvOutputShape(t,r,i,n,a,s,o){if(t.length<=0||r.length<=0)throw new Error("invalid input tensor dims or invalid filter tensor dims");let u=[t[0],r[0]];return gi.computeShapeHelper(!1,t,u,i,n,a,s,o),u}static computeShapeHelper(t,r,i,n,a,s,o,u,d=0){if(t)for(let h=0;h<r.length-2;h++)i.push(1);else for(let h=0;h<r.length-2;h++)i.push(gi.adjustPadAndReturnShape(r[h+2],n[h],a[h],s[h],o,h,h+r.length-2,u,d))}static computeOutputSize(t,r,i,n,a){let s=Math.floor(t/r)+1;return a===1&&(s=Math.ceil(t/r)+1,(s-1)*r>=i+n&&(s-=1)),s}static adjustPadAndReturnShape(t,r,i,n,a,s,o,u,d=0){let h=i*(n-1)+1;if(u&&u!=="NOTSET")switch(u){case"VALID":return a[s]=0,a[o]=0,gi.computeOutputSize(t-h,r,t,0,d);case"SAME_LOWER":case"SAME_UPPER":if(i!==1)throw new Error("Dilation not supported for SAME_UPPER or SAME_LOWER");{let p=(Math.floor((t+r-1)/r)-1)*r+n-t;return a[s]=Math.floor(u==="SAME_LOWER"?(p+1)/2:p/2),a[o]=p-a[s],gi.computeOutputSize(t+a[s]+a[o]-h,r,t,a[s],d)}default:throw new Error("Unsupported AutoPad type")}else return gi.computeOutputSize(t+a[s]+a[o]-h,r,t,a[s],d)}},S3=class{static getShapeOfGemmResult(e,t,r,i,n){if(e.length!==2||r.length!==2)throw new Error("shape need to be of size 2");let a,s,o;t?(a=e[1],s=e[0]):(a=e[0],s=e[1]);let u=-1;if(i?(o=r[0],u=1):(o=r[1],u=0),r[u]!==s)throw new Error("dimension mismatch");if(a<=0||o<=0||s<=0)throw new Error("invalid shape specified");if(n&&!Dn.isValidBroadcast(n,[a,o]))throw new Error("gemm: invalid bias shape for broadcast");return[a,o,s]}},I3=-34028234663852886e22,A3=34028234663852886e22}),pc,C3=M(()=>{"use strict";le(),pc=(e,t)=>new($o(t))(e)}),Xl,z0,Yl,B0,Zl,N0,Ql,Jl,ed,M0,O3,HE=M(()=>{"use strict";le(),Qr(),Xl=new Map([["float32",32],["float16",16],["int32",32],["uint32",32],["int64",64],["uint64",64],["int8",8],["uint8",8],["int4",4],["uint4",4]]),z0=(e,t)=>{if(t==="int32")return e;let r=Xl.get(t);if(!r)throw new Error(`WebNN backend does not support data type: ${t}`);let i=r/8;if(e.byteLength%i!==0)throw new Error(`Invalid Uint8Array length - must be a multiple of ${i}.`);let n=e.byteLength/i,a=new($o(t))(e.buffer,e.byteOffset,n);switch(t){case"int64":case"uint64":{let s=new Int32Array(n);for(let o=0;o<n;o++){let u=a[o];if(u>2147483647n||u<-2147483648n)throw new Error("Can not convert int64 data to int32 - value out of range.");s[o]=Number(u)}return new Uint8Array(s.buffer)}case"int8":case"uint8":case"uint32":{if(t==="uint32"&&a.some(o=>o>2147483647))throw new Error("Can not convert uint32 data to int32 - value out of range.");let s=Int32Array.from(a,Number);return new Uint8Array(s.buffer)}default:throw new Error(`Unsupported data conversion from ${t} to 'int32'`)}},Yl=(e,t)=>{if(t==="int32")return e;if(e.byteLength%4!==0)throw new Error("Invalid Uint8Array length - must be a multiple of 4 (int32).");let r=e.byteLength/4,i=new Int32Array(e.buffer,e.byteOffset,r);switch(t){case"int64":{let n=BigInt64Array.from(i,BigInt);return new Uint8Array(n.buffer)}case"uint64":{if(i.some(a=>a<0))throw new Error("Can not convert int32 data to uin64 - negative value found.");let n=BigUint64Array.from(i,BigInt);return new Uint8Array(n.buffer)}case"int8":{if(i.some(a=>a<-128||a>127))throw new Error("Can not convert int32 data to int8 - value out of range.");let n=Int8Array.from(i,Number);return new Uint8Array(n.buffer)}case"uint8":{if(i.some(n=>n<0||n>255))throw new Error("Can not convert int32 data to uint8 - value out of range.");return Uint8Array.from(i,Number)}case"uint32":{if(i.some(a=>a<0))throw new Error("Can not convert int32 data to uint32 - negative value found.");let n=Uint32Array.from(i,Number);return new Uint8Array(n.buffer)}default:throw new Error(`Unsupported data conversion from 'int32' to ${t}`)}},B0=1,Zl=()=>B0++,N0=new Map([["int8","int32"],["uint8","int32"],["uint32","int32"],["int64","int32"]]),Ql=(e,t)=>{let r=Xl.get(e);if(!r)throw new Error(`WebNN backend does not support data type: ${e}`);return t.length>0?Math.ceil(t.reduce((i,n)=>i*n)*r/8):0},Jl=class{constructor(e){this.isDataConverted=!1;let{sessionId:t,context:r,tensor:i,dataType:n,shape:a,fallbackDataType:s}=e;this.sessionId=t,this.mlContext=r,this.mlTensor=i,this.dataType=n,this.tensorShape=a,this.fallbackDataType=s}get tensor(){return this.mlTensor}get type(){return this.dataType}get fallbackType(){return this.fallbackDataType}get shape(){return this.tensorShape}get byteLength(){return Ql(this.dataType,this.tensorShape)}destroy(){xe("verbose",()=>"[WebNN] TensorWrapper.destroy"),this.mlTensor.destroy()}write(e){this.mlContext.writeTensor(this.mlTensor,e)}async read(e){if(this.fallbackDataType){let t=await this.mlContext.readTensor(this.mlTensor),r=Yl(new Uint8Array(t),this.dataType);if(e){(e instanceof ArrayBuffer?new Uint8Array(e):new Uint8Array(e.buffer,e.byteOffset,e.byteLength)).set(r);return}else return new Uint8Array(r).buffer}else return e?this.mlContext.readTensor(this.mlTensor,e):this.mlContext.readTensor(this.mlTensor)}canReuseTensor(e,t,r){return this.mlContext===e&&this.dataType===t&&this.tensorShape.length===r.length&&this.tensorShape.every((i,n)=>i===r[n])}setIsDataConverted(e){this.isDataConverted=e}},ed=class{constructor(e,t){this.tensorManager=e,this.wrapper=t}get tensorWrapper(){return this.wrapper}releaseTensor(){this.tensorWrapper&&(this.tensorManager.releaseTensor(this.tensorWrapper),this.wrapper=void 0)}async ensureTensor(e,t,r,i){let n=this.tensorManager.getMLContext(e),a=this.tensorManager.getMLOpSupportLimits(e),s;if(!a?.input.dataTypes.includes(t)){if(s=N0.get(t),!s||!a?.input.dataTypes.includes(s))throw new Error(`WebNN backend does not support data type: ${t}`);xe("verbose",()=>`[WebNN] TensorIdTracker.ensureTensor: fallback dataType from ${t} to ${s}`)}if(this.wrapper){if(this.wrapper.canReuseTensor(n,t,r))return this.wrapper.tensor;if(i){if(this.wrapper.byteLength!==Ql(t,r))throw new Error("Unable to copy data to tensor with different size.");this.activeUpload=new Uint8Array(await this.wrapper.read())}this.tensorManager.releaseTensor(this.wrapper)}let o=typeof MLTensorUsage>"u"?void 0:MLTensorUsage.READ|MLTensorUsage.WRITE;return this.wrapper=await this.tensorManager.getCachedTensor(e,t,r,o,!0,!0,s),i&&this.activeUpload&&(this.wrapper.write(this.activeUpload),this.activeUpload=void 0),this.wrapper.tensor}upload(e){let t=e;if(this.wrapper){if(this.wrapper.fallbackType)if(this.wrapper.fallbackType==="int32")t=z0(e,this.wrapper.type),this.wrapper.setIsDataConverted(!0);else throw new Error(`Unsupported fallback data type: ${this.wrapper.fallbackType}`);if(e.byteLength===this.wrapper.byteLength){this.wrapper.write(t);return}else xe("verbose",()=>"Data size does not match tensor size. Releasing tensor."),this.releaseTensor()}this.activeUpload?this.activeUpload.set(t):this.activeUpload=new Uint8Array(t)}async download(e){if(this.activeUpload){let t=this.wrapper?.isDataConverted?Yl(this.activeUpload,this.wrapper?.type):this.activeUpload;if(e){e instanceof ArrayBuffer?new Uint8Array(e).set(t):new Uint8Array(e.buffer,e.byteOffset,e.byteLength).set(t);return}else return t.buffer}if(!this.wrapper)throw new Error("Tensor has not been created.");return e?this.wrapper.read(e):this.wrapper.read()}},M0=class{constructor(e){this.backend=e,this.tensorTrackersById=new Map,this.freeTensors=[],this.externalTensors=new Set}getMLContext(e){let t=this.backend.getMLContext(e);if(!t)throw new Error("MLContext not found for session.");return t}getMLOpSupportLimits(e){return this.backend.getMLOpSupportLimits(e)}reserveTensorId(){let e=Zl();return this.tensorTrackersById.set(e,new ed(this)),e}releaseTensorId(e){let t=this.tensorTrackersById.get(e);t&&(this.tensorTrackersById.delete(e),t.tensorWrapper&&this.releaseTensor(t.tensorWrapper))}async ensureTensor(e,t,r,i,n){xe("verbose",()=>`[WebNN] TensorManager.ensureTensor {tensorId: ${t}, dataType: ${r}, shape: ${i}, copyOld: ${n}}`);let a=this.tensorTrackersById.get(t);if(!a)throw new Error("Tensor not found.");return a.ensureTensor(e,r,i,n)}upload(e,t){let r=this.tensorTrackersById.get(e);if(!r)throw new Error("Tensor not found.");r.upload(t)}async download(e,t){xe("verbose",()=>`[WebNN] TensorManager.download {tensorId: ${e}, dstBuffer: ${t?.byteLength}}`);let r=this.tensorTrackersById.get(e);if(!r)throw new Error("Tensor not found.");return r.download(t)}releaseTensorsForSession(e){for(let t of this.freeTensors)t.sessionId===e&&t.destroy();this.freeTensors=this.freeTensors.filter(t=>t.sessionId!==e)}registerTensor(e,t,r,i){let n=this.getMLContext(e),a=Zl(),s=new Jl({sessionId:e,context:n,tensor:t,dataType:r,shape:i});return this.tensorTrackersById.set(a,new ed(this,s)),this.externalTensors.add(s),a}async getCachedTensor(e,t,r,i,n,a,s){let o=this.getMLContext(e);for(let[d,h]of this.freeTensors.entries())if(h.canReuseTensor(o,t,r)){xe("verbose",()=>`[WebNN] Reusing tensor {dataType: ${t}, ${s?`fallbackDataType: ${s},`:""} shape: ${r}`);let p=this.freeTensors.splice(d,1)[0];return p.sessionId=e,p}xe("verbose",()=>`[WebNN] MLContext.createTensor {dataType: ${t}, ${s?`fallbackDataType: ${s},`:""} shape: ${r}}`);let u=await o.createTensor({dataType:s??t,shape:r,dimensions:r,usage:i,writable:n,readable:a});return new Jl({sessionId:e,context:o,tensor:u,dataType:t,shape:r,fallbackDataType:s})}releaseTensor(e){this.externalTensors.has(e)&&this.externalTensors.delete(e),this.freeTensors.push(e)}},O3=(...e)=>new M0(...e)}),wa,D0,R3,KE=M(()=>{"use strict";le(),tn(),C3(),HE(),Qr(),wa=new Map([[1,"float32"],[10,"float16"],[6,"int32"],[12,"uint32"],[7,"int64"],[13,"uint64"],[22,"int4"],[21,"uint4"],[3,"int8"],[2,"uint8"],[9,"uint8"]]),D0=(e,t)=>{if(e===t)return!0;if(e===void 0||t===void 0)return!1;let r=Object.keys(e).sort(),i=Object.keys(t).sort();return r.length===i.length&&r.every((n,a)=>n===i[a]&&e[n]===t[n])},R3=class{constructor(e){this.tensorManager=O3(this),this.mlContextBySessionId=new Map,this.sessionIdsByMLContext=new Map,this.mlContextCache=[],this.sessionGraphInputs=new Map,this.sessionGraphOutputs=new Map,this.temporaryGraphInputs=[],this.temporaryGraphOutputs=[],this.temporarySessionTensorIds=new Map,this.mlOpSupportLimitsBySessionId=new Map,hc(e.logLevel,!!e.debug)}get currentSessionId(){if(this.activeSessionId===void 0)throw new Error("No active session");return this.activeSessionId}onRunStart(e){xe("verbose",()=>`[WebNN] onRunStart {sessionId: ${e}}`),this.activeSessionId=e}onRunEnd(e){xe("verbose",()=>`[WebNN] onRunEnd {sessionId: ${e}}`);let t=this.temporarySessionTensorIds.get(e);if(t){for(let r of t)xe("verbose",()=>`[WebNN] releasing temporary tensor {tensorId: ${r}}`),this.tensorManager.releaseTensorId(r);this.temporarySessionTensorIds.delete(e),this.activeSessionId=void 0}}async createMLContext(e){if(e instanceof GPUDevice){let r=this.mlContextCache.findIndex(i=>i.gpuDevice===e);if(r!==-1)return this.mlContextCache[r].mlContext;{let i=await navigator.ml.createContext(e);return this.mlContextCache.push({gpuDevice:e,mlContext:i}),i}}else if(e===void 0){let r=this.mlContextCache.findIndex(i=>i.options===void 0&&i.gpuDevice===void 0);if(r!==-1)return this.mlContextCache[r].mlContext;{let i=await navigator.ml.createContext();return this.mlContextCache.push({mlContext:i}),i}}let t=this.mlContextCache.findIndex(r=>D0(r.options,e));if(t!==-1)return this.mlContextCache[t].mlContext;{let r=await navigator.ml.createContext(e);return this.mlContextCache.push({options:e,mlContext:r}),r}}registerMLContext(e,t){this.mlContextBySessionId.set(e,t);let r=this.sessionIdsByMLContext.get(t);r||(r=new Set,this.sessionIdsByMLContext.set(t,r)),r.add(e),this.mlOpSupportLimitsBySessionId.has(e)||this.mlOpSupportLimitsBySessionId.set(e,t.opSupportLimits()),this.temporaryGraphInputs.length>0&&(this.sessionGraphInputs.set(e,this.temporaryGraphInputs),this.temporaryGraphInputs=[]),this.temporaryGraphOutputs.length>0&&(this.sessionGraphOutputs.set(e,this.temporaryGraphOutputs),this.temporaryGraphOutputs=[])}onReleaseSession(e){this.sessionGraphInputs.delete(e),this.sessionGraphOutputs.delete(e);let t=this.mlContextBySessionId.get(e);if(!t)return;this.tensorManager.releaseTensorsForSession(e),this.mlContextBySessionId.delete(e),this.mlOpSupportLimitsBySessionId.delete(e);let r=this.sessionIdsByMLContext.get(t);if(r.delete(e),r.size===0){this.sessionIdsByMLContext.delete(t);let i=this.mlContextCache.findIndex(n=>n.mlContext===t);i!==-1&&this.mlContextCache.splice(i,1)}}getMLContext(e){return this.mlContextBySessionId.get(e)}getMLOpSupportLimits(e){return this.mlOpSupportLimitsBySessionId.get(e)}reserveTensorId(){return this.tensorManager.reserveTensorId()}releaseTensorId(e){xe("verbose",()=>`[WebNN] releaseTensorId {tensorId: ${e}}`),this.tensorManager.releaseTensorId(e)}async ensureTensor(e,t,r,i,n){let a=wa.get(r);if(!a)throw new Error(`Unsupported ONNX data type: ${r}`);return this.tensorManager.ensureTensor(e??this.currentSessionId,t,a,i,n)}async createTemporaryTensor(e,t,r){xe("verbose",()=>`[WebNN] createTemporaryTensor {onnxDataType: ${t}, shape: ${r}}`);let i=wa.get(t);if(!i)throw new Error(`Unsupported ONNX data type: ${t}`);let n=this.tensorManager.reserveTensorId();await this.tensorManager.ensureTensor(e,n,i,r,!1);let a=this.temporarySessionTensorIds.get(e);return a?a.push(n):this.temporarySessionTensorIds.set(e,[n]),n}uploadTensor(e,t){if(!Ae().shouldTransferToMLTensor)throw new Error("Trying to upload to a MLTensor while shouldTransferToMLTensor is false");xe("verbose",()=>`[WebNN] uploadTensor {tensorId: ${e}, data: ${t.byteLength}}`),this.tensorManager.upload(e,t)}async downloadTensor(e,t){return this.tensorManager.download(e,t)}createMLTensorDownloader(e,t){return async()=>{let r=await this.tensorManager.download(e);return pc(r,t)}}registerMLTensor(e,t,r,i){let n=wa.get(r);if(!n)throw new Error(`Unsupported ONNX data type: ${r}`);let a=this.tensorManager.registerTensor(e,t,n,i);return xe("verbose",()=>`[WebNN] registerMLTensor {tensor: ${t}, dataType: ${n}, dimensions: ${i}} -> {tensorId: ${a}}`),a}registerGraphInput(e){this.temporaryGraphInputs.push(e)}registerGraphOutput(e){this.temporaryGraphOutputs.push(e)}isGraphInput(e,t){let r=this.sessionGraphInputs.get(e);return r?r.includes(t):!1}isGraphOutput(e,t){let r=this.sessionGraphOutputs.get(e);return r?r.includes(t):!1}isGraphInputOutputTypeSupported(e,t,r=!0){let i=wa.get(Ki(t)),n=this.mlOpSupportLimitsBySessionId.get(e);return typeof i>"u"?!1:r?!!n?.input.dataTypes.includes(i):!!n?.output.dataTypes.includes(i)}flush(){}}}),fc=M(()=>{"use strict"}),td,Js,eo,L0,P0,rd,Fd,U0,z3,XE=M(()=>{"use strict";Qr(),fc(),td=new Map([[64,250],[128,200],[256,200],[512,200],[2048,230],[4096,200],[8192,50],[16384,50],[32768,50],[65536,50],[131072,50],[262144,50],[524288,50],[1048576,50],[2097152,30],[4194304,20],[8388608,10],[12582912,10],[16777216,10],[26214400,15],[33554432,22],[44236800,2],[58982400,6],[67108864,6],[134217728,6],[167772160,6]]),Js=[],eo=e=>Math.ceil(Number(e)/16)*16,L0=e=>{for(let t=0;t<Js.length;t++){let r=Js[t];if(e<=r)return r}return Math.ceil(e/16)*16},P0=1,rd=()=>P0++,Fd=async(e,t,r,i)=>{let n=eo(r),a=e.device.createBuffer({size:n,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ});try{let s=e.getCommandEncoder();e.endComputePass(),s.copyBufferToBuffer(t,0,a,0,n),e.flush(),await a.mapAsync(GPUMapMode.READ);let o=a.getMappedRange();if(i){let u=i();return u.set(new Uint8Array(o,0,r)),u}else return new Uint8Array(o.slice(0,r))}finally{a.destroy()}},U0=class{constructor(e){this.backend=e,this.storageCache=new Map,this.freeBuffers=new Map,this.freeUniformBuffers=new Map,this.buffersPending=[],this.capturedPendingBuffers=new Map;for(let[t]of td)Js.push(t),this.freeBuffers.set(t,[]),this.freeUniformBuffers.set(t,[]);this.sessionCount=0}upload(e,t){let r=t.buffer,i=t.byteOffset,n=t.byteLength,a=eo(n),s=this.storageCache.get(e);if(!s)throw new Error("gpu data for uploading does not exist");if(Number(s.originalSize)!==n)throw new Error(`inconsistent data size. gpu data size=${s.originalSize}, data size=${n}`);if(a===n&&i%4===0)this.backend.device.queue.writeBuffer(s.gpuData.buffer,0,r,i,n);else{let o=new Uint8Array(a);o.set(t),this.backend.device.queue.writeBuffer(s.gpuData.buffer,0,o,0,a)}xe("verbose",()=>`[WebGPU] GpuDataManager.upload(id=${e})`)}memcpy(e,t){let r=this.storageCache.get(e);if(!r)throw new Error("source gpu data for memcpy does not exist");let i=this.storageCache.get(t);if(!i)throw new Error("destination gpu data for memcpy does not exist");if(r.originalSize!==i.originalSize)throw new Error("inconsistent source and destination gpu data size");let n=eo(r.originalSize),a=this.backend.getCommandEncoder();this.backend.endComputePass(),a.copyBufferToBuffer(r.gpuData.buffer,0,i.gpuData.buffer,0,n)}registerExternalBuffer(e,t,r){let i;if(r){if(i=r[0],e===r[1])return xe("verbose",()=>`[WebGPU] GpuDataManager.registerExternalBuffer(size=${t}) => id=${i}, buffer is the same, skip.`),i;if(this.backend.capturedCommandList.has(this.backend.currentSessionId))throw new Error(`Registering a different external buffer under graph capture mode is not supported yet.
             Please use the previous external buffer!`)}else i=rd();return this.storageCache.set(i,{gpuData:{id:i,type:0,buffer:e},originalSize:t}),xe("verbose",()=>`[WebGPU] GpuDataManager.registerExternalBuffer(size=${t}) => id=${i}, registered.`),i}unregisterExternalBuffer(e){e!==void 0&&(this.storageCache.delete(e),xe("verbose",()=>`[WebGPU] GpuDataManager.unregisterExternalBuffer() => id=${e}`))}create(e,t=GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_SRC|GPUBufferUsage.COPY_DST){let r=L0(e),i,n=(t&GPUBufferUsage.STORAGE)===GPUBufferUsage.STORAGE,a=(t&GPUBufferUsage.UNIFORM)===GPUBufferUsage.UNIFORM;if(n||a){let o=(n?this.freeBuffers:this.freeUniformBuffers).get(r);o?o.length>0?i=o.pop():i=this.backend.device.createBuffer({size:r,usage:t}):i=this.backend.device.createBuffer({size:r,usage:t})}else i=this.backend.device.createBuffer({size:r,usage:t});let s={id:rd(),type:0,buffer:i};return this.storageCache.set(s.id,{gpuData:s,originalSize:Number(e)}),xe("verbose",()=>`[WebGPU] GpuDataManager.create(size=${e}) => id=${s.id}`),s}get(e){return this.storageCache.get(e)?.gpuData}release(e){let t=typeof e=="bigint"?Number(e):e,r=this.storageCache.get(t);if(!r){if(this.storageCache.size===0)return 0;throw new Error("releasing data does not exist")}return xe("verbose",()=>`[WebGPU] GpuDataManager.release(id=${t}), gpuDataId=${r.gpuData.id}`),this.storageCache.delete(t),this.buffersPending.push(r.gpuData.buffer),r.originalSize}async download(e,t){let r=this.storageCache.get(Number(e));if(!r)throw new Error("data does not exist");await Fd(this.backend,r.gpuData.buffer,r.originalSize,t)}refreshPendingBuffers(){if(this.buffersPending.length!==0)if(this.backend.sessionStatus==="default"){for(let e of this.buffersPending){let t=td.get(e.size);if((e.usage&GPUBufferUsage.STORAGE)===GPUBufferUsage.STORAGE){let r=this.freeBuffers.get(e.size)||[];t===void 0||r.length>=t?e.destroy():r.push(e)}else if((e.usage&GPUBufferUsage.UNIFORM)===GPUBufferUsage.UNIFORM){let r=this.freeUniformBuffers.get(e.size)||[];t===void 0||r.length>=t?e.destroy():r.push(e)}else e.destroy()}this.buffersPending=[]}else{let e=this.capturedPendingBuffers.get(this.backend.currentSessionId);e||(e=[],this.capturedPendingBuffers.set(this.backend.currentSessionId,e));for(let t of this.buffersPending)e.push(t);this.buffersPending=[]}}dispose(){this.freeBuffers.forEach(e=>{e.forEach(t=>{t.destroy()})}),this.freeUniformBuffers.forEach(e=>{e.forEach(t=>{t.destroy()})}),this.storageCache.forEach(e=>{e.gpuData.buffer.destroy()}),this.capturedPendingBuffers.forEach(e=>{e.forEach(t=>{t.destroy()})}),this.storageCache=new Map,this.freeBuffers=new Map,this.freeUniformBuffers=new Map,this.capturedPendingBuffers=new Map}onCreateSession(){this.sessionCount+=1}onReleaseSession(e){let t=this.capturedPendingBuffers.get(e);t&&(t.forEach(r=>{r.destroy()}),this.capturedPendingBuffers.delete(e)),this.sessionCount-=1,this.sessionCount===0&&(xe("warning",()=>"[WebGPU] Clearing webgpu buffer cache"),this.storageCache.forEach(r=>{r.gpuData.buffer.destroy()}),this.storageCache=new Map)}},z3=(...e)=>new U0(...e)}),F0,Ce,Xe=M(()=>{"use strict";F0=class{constructor(e){Object.assign(this,e)}get cacheKey(){return this.key||(this.key=Object.getOwnPropertyNames(this).sort().map(e=>`${this[e]}`).join(";")),this.key}},Ce=e=>new F0(e)}),Ln,to,ft,pt,ee,Ke,Gd,Mn,yi,Z,va,N,X,B3,mc,G0,N3,pe=M(()=>{"use strict";le(),he(),Ln=64,to=(e,t)=>{if(t===3)throw new Error("vec3 has same alignment as vec4, use vec4 instead");switch(Number(e)){case 10:return t>1?`vec${t}<f16>`:"f16";case 1:return t>1?`vec${t}<f32>`:"f32";case 6:return t>1?`vec${t}<i32>`:"i32";case 12:return t>1?`vec${t}<u32>`:"u32";case 7:if(t>1)throw new Error("currently not supported vecX of uint64 yet");return["vec2<u32>","i32"];case 13:if(t>1)throw new Error("currently not supported vecX of uint64 yet");return["vec2<u32>","u32"];case 9:if(t!==4)throw new Error("bool must be vec4");return["u32","vec4<bool>"];case 22:return"i32";case 21:return"u32";default:throw new Error(`Unknown data type: ${e}`)}},ft=(e,t=1)=>{let r=to(e,t);return typeof r=="string"?r:r[0]},pt=(e,t=1)=>{let r=to(e,t);return typeof r=="string"?r:r[1]},ee=(...e)=>{let t=[];return e.forEach(r=>{r.length!==0&&t.push({type:12,data:r},{type:12,data:z.computeStrides(r)})}),t},Ke=e=>e%4===0?4:e%2===0?2:1,Gd=(e="f32",t,r="0")=>!t||t===1?`${e}(${r})`:`vec${t}<${e}>(${r})`,Mn=(e,t,r)=>e==="f32"?r:t===1?`f32(${r})`:`vec${t}<f32>(${r})`,yi=(e,t)=>t===4?`(${e}.x + ${e}.y + ${e}.z + ${e}.w)`:t===2?`(${e}.x + ${e}.y)`:t===3?`(${e}.x + ${e}.y + ${e}.z)`:e,Z=(e,t,r,i)=>e.startsWith("uniforms.")&&r>4?typeof t=="string"?i==="f16"?`${e}[(${t}) / 8][(${t}) % 8 / 4][(${t}) % 8 % 4]`:`${e}[(${t}) / 4][(${t}) % 4]`:i==="f16"?`${e}[${Math.floor(t/8)}][${Math.floor(t%8/4)}][${t%8%4}]`:`${e}[${Math.floor(t/4)}][${t%4}]`:r>1?`${e}[${t}]`:e,va=(e,t,r,i,n)=>{let a=typeof r=="number",s=a?r:r.length,o=[...new Array(s).keys()],u=s<2?"u32":s<=4?`vec${s}<u32>`:`array<u32, ${s}>`,d=to(t,n),h=typeof d=="string"?d:d[1],p=typeof d=="string"?d:d[0],f={indices:u,value:h,storage:p,tensor:t},g=L=>typeof L=="string"?L:`${L}u`,y={offsetToIndices:!1,indicesToOffset:!1,broadcastedIndicesToOffset:!1,set:!1,setByIndices:!1,get:!1,getByIndices:!1},b=a?"uniforms.":"",E=`${b}${e}_shape`,v=`${b}${e}_strides`,w="";for(let L=0;L<s-1;L++)w+=`
    let dim${L} = current / ${Z(v,L,s)};
    let rest${L} = current % ${Z(v,L,s)};
    indices[${L}] = dim${L};
    current = rest${L};
    `;w+=`indices[${s-1}] = current;`;let k=s<2?"":`
  fn o2i_${e}(offset: u32) -> ${f.indices} {
    var indices: ${f.indices};
    var current = offset;
    ${w}
    return indices;
  }`,T=L=>(y.offsetToIndices=!0,s<2?L:`o2i_${e}(${L})`),I=[];if(s>=2)for(let L=s-1;L>=0;L--)I.push(`${Z(v,L,s)} * (indices[${L}])`);let A=s<2?"":`
  fn i2o_${e}(indices: ${f.indices}) -> u32 {
    return ${I.join("+")};
  }`,O=L=>(y.indicesToOffset=!0,s<2?L:`i2o_${e}(${L})`),x=(...L)=>s===0?"0u":`${f.indices}(${L.map(g).join(",")})`,D=(L,H)=>s<2?`${L}`:`${Z(L,H,s)}`,V=(L,H,j)=>s<2?`${L}=${j};`:`${Z(L,H,s)}=${j};`,te={},Y=(L,H)=>{y.broadcastedIndicesToOffset=!0;let j=`${H.name}broadcastedIndicesTo${e}Offset`;if(j in te)return`${j}(${L})`;let K=[];for(let Pe=s-1;Pe>=0;Pe--){let tr=H.indicesGet("outputIndices",Pe+H.rank-s);K.push(`${D(v,Pe)} * (${tr} % ${D(E,Pe)})`)}return te[j]=`fn ${j}(outputIndices: ${H.type.indices}) -> u32 {
             return ${K.length>0?K.join("+"):"0u"};
           }`,`${j}(${L})`},ie=(L,H)=>(()=>{if(f.storage===f.value)return`${e}[${L}]=${H};`;if(f.storage==="vec2<u32>"&&f.value==="i32")return`${e}[${L}]=vec2<u32>(u32(${H}), select(0u, 0xFFFFFFFFu, ${H} < 0));`;if(f.storage==="vec2<u32>"&&f.value==="u32")return`${e}[${L}]=vec2<u32>(u32(${H}), 0u);`;if(f.storage==="u32"&&f.value==="vec4<bool>")return`${e}[${L}]=dot(vec4<u32>(0x1, 0x100, 0x10000, 0x1000000), vec4<u32>(${H}));`;throw new Error(`not supported combination of storage type ${f.storage} and value type ${f.value} yet`)})(),ne=L=>(()=>{if(f.storage===f.value)return`${e}[${L}]`;if(f.storage==="vec2<u32>"&&f.value==="i32")return`i32(${e}[${L}].x)`;if(f.storage==="vec2<u32>"&&f.value==="u32")return`u32(${e}[${L}].x)`;if(f.storage==="u32"&&f.value==="vec4<bool>")return`vec4<bool>(bool(${e}[${L}] & 0xFFu), bool(${e}[${L}] & 0xFF00u), bool(${e}[${L}] & 0xFF0000u), bool(${e}[${L}] & 0xFF000000u))`;throw new Error(`not supported combination of storage type ${f.storage} and value type ${f.value} yet`)})(),R=s<2?"":`
  fn get_${e}ByIndices(indices: ${f.indices}) -> ${h} {
    return ${ne(`i2o_${e}(indices)`)};
  }`,F=s<2?"":(()=>{let L=o.map(j=>`d${j}: u32`).join(", "),H=o.map(j=>`d${j}`).join(", ");return`
  fn get_${e}(${L}) -> ${h} {
    return get_${e}ByIndices(${x(H)});
  }`})(),P=(...L)=>{if(L.length!==s)throw new Error(`indices length must be ${s}`);let H=L.map(g).join(",");return s===0?ne("0u"):s===1?ne(H[0]):(y.get=!0,y.getByIndices=!0,y.indicesToOffset=!0,`get_${e}(${H})`)},we=L=>s<2?ne(L):(y.getByIndices=!0,y.indicesToOffset=!0,`get_${e}ByIndices(${L})`),oe=s<2?"":`
  fn set_${e}ByIndices(indices: ${f.indices}, value: ${h}) {
    ${ie(`i2o_${e}(indices)`,"value")}
  }`,ce=s<2?"":(()=>{let L=o.map(j=>`d${j}: u32`).join(", "),H=o.map(j=>`d${j}`).join(", ");return`
  fn set_${e}(${L}, value: ${h}) {
    set_${e}ByIndices(${x(H)}, value);
  }`})();return{impl:()=>{let L=[],H=!1;return y.offsetToIndices&&(L.push(k),H=!0),y.indicesToOffset&&(L.push(A),H=!0),y.broadcastedIndicesToOffset&&(Object.values(te).forEach(j=>L.push(j)),H=!0),y.set&&(L.push(ce),H=!0),y.setByIndices&&(L.push(oe),H=!0),y.get&&(L.push(F),H=!0),y.getByIndices&&(L.push(R),H=!0),!a&&H&&L.unshift(`const ${E} = ${f.indices}(${r.join(",")});`,`const ${v} = ${f.indices}(${z.computeStrides(r).join(",")});`),L.join(`
`)},type:f,offsetToIndices:T,indicesToOffset:O,broadcastedIndicesToOffset:Y,indices:x,indicesGet:D,indicesSet:V,set:(...L)=>{if(L.length!==s+1)throw new Error(`indices length must be ${s}`);let H=L[s];if(typeof H!="string")throw new Error("value must be string");let j=L.slice(0,s).map(g).join(",");return s===0?ie("0u",H):s===1?ie(j[0],H):(y.set=!0,y.setByIndices=!0,y.indicesToOffset=!0,`set_${e}(${j}, ${H})`)},setByOffset:ie,setByIndices:(L,H)=>s<2?ie(L,H):(y.setByIndices=!0,y.indicesToOffset=!0,`set_${e}ByIndices(${L}, ${H});`),get:P,getByOffset:ne,getByIndices:we,usage:i,name:e,strides:v,shape:E,rank:s}},N=(e,t,r,i=1)=>va(e,t,r,"input",i),X=(e,t,r,i=1)=>va(e,t,r,"output",i),B3=(e,t,r)=>va(e,t,r,"atomicOutput",1),mc=(e,t,r,i=1)=>va(e,t,r,"internal",i),G0=class{constructor(e,t){this.normalizedDispatchGroup=e,this.limits=t,this.internalVariables=[],this.variables=[],this.uniforms=[],this.variableIndex=0}guardAgainstOutOfBoundsWorkgroupSizes(e){return`if (global_idx >= ${typeof e=="number"?`${e}u`:e}) { return; }`}mainStart(e=Ln){let t=typeof e=="number"?e:e[0],r=typeof e=="number"?1:e[1],i=typeof e=="number"?1:e[2];if(t>this.limits.maxComputeWorkgroupSizeX||r>this.limits.maxComputeWorkgroupSizeY||i>this.limits.maxComputeWorkgroupSizeZ)throw new Error(`workgroup size [${t}, ${r}, ${i}] exceeds the maximum workgroup size [${this.limits.maxComputeWorkgroupSizeX}, ${this.limits.maxComputeWorkgroupSizeY}, ${this.limits.maxComputeWorkgroupSizeZ}].`);if(t*r*i>this.limits.maxComputeInvocationsPerWorkgroup)throw new Error(`workgroup size [${t}, ${r}, ${i}] exceeds the maximum workgroup invocations ${this.limits.maxComputeInvocationsPerWorkgroup}.`);let n=this.normalizedDispatchGroup[1]===1&&this.normalizedDispatchGroup[2]===1,a=n?`@builtin(global_invocation_id) global_id : vec3<u32>,
    @builtin(workgroup_id) workgroup_id : vec3<u32>,
    @builtin(local_invocation_index) local_idx : u32,
    @builtin(local_invocation_id) local_id : vec3<u32>`:`@builtin(global_invocation_id) global_id : vec3<u32>,
                                             @builtin(local_invocation_id) local_id : vec3<u32>,
    @builtin(local_invocation_index) local_idx : u32,
    @builtin(workgroup_id) workgroup_id : vec3<u32>,
    @builtin(num_workgroups) num_workgroups : vec3<u32>`,s=n?`let global_idx = global_id.x;
         let workgroup_index = workgroup_id.x;`:`let workgroup_index = workgroup_id.z * num_workgroups[0] * num_workgroups[1] +
             workgroup_id.y * num_workgroups[0] + workgroup_id.x;
         let global_idx = workgroup_index * ${t*r*i}u + local_idx;`;return`@compute @workgroup_size(${t}, ${r}, ${i})
  fn main(${a}) {
    ${s}
  `}appendVariableUniforms(e){e.rank!==0&&(e.shape.startsWith("uniforms.")&&this.uniforms.push({name:e.shape.replace("uniforms.",""),type:"u32",length:e.rank}),e.strides.startsWith("uniforms.")&&this.uniforms.push({name:e.strides.replace("uniforms.",""),type:"u32",length:e.rank}))}declareVariable(e,t){if(e.usage==="internal")throw new Error("cannot use internal variable with declareVariable(). use registerInternalVariables() instead.");this.variables.push(e),this.appendVariableUniforms(e);let r=e.usage==="input"?"read":"read_write",i=e.usage==="atomicOutput"?"atomic<i32>":e.type.storage;return`@group(0) @binding(${t}) var<storage, ${r}> ${e.name}: array<${i}>;`}declareVariables(...e){return e.map(t=>this.declareVariable(t,this.variableIndex++)).join(`
`)}registerInternalVariable(e){if(e.usage!=="internal")throw new Error("cannot use input or output variable with registerInternalVariable(). use declareVariables() instead.");this.internalVariables.push(e),this.appendVariableUniforms(e)}registerInternalVariables(...e){return e.forEach(t=>this.registerInternalVariable(t)),this}registerUniform(e,t,r=1){return this.uniforms.push({name:e,type:t,length:r}),this}registerUniforms(e){return this.uniforms=this.uniforms.concat(e),this}uniformDeclaration(){if(this.uniforms.length===0)return"";let e=[];for(let{name:t,type:r,length:i}of this.uniforms)if(i&&i>4)r==="f16"?e.push(`@align(16) ${t}:array<mat2x4<${r}>, ${Math.ceil(i/8)}>`):e.push(`${t}:array<vec4<${r}>, ${Math.ceil(i/4)}>`);else{let n=i==null||i===1?r:`vec${i}<${r}>`;e.push(`${t}:${n}`)}return`
      struct Uniforms { ${e.join(", ")} };
      @group(0) @binding(${this.variableIndex}) var<uniform> uniforms: Uniforms;`}get additionalImplementations(){return this.uniformDeclaration()+this.variables.map(e=>e.impl()).join(`
`)+this.internalVariables.map(e=>e.impl()).join(`
`)}get variablesInfo(){if(this.uniforms.length===0)return;let e=t=>[12,10,1,6][["u32","f16","f32","i32"].indexOf(t)];return this.uniforms.map(t=>[e(t.type),t.length??1])}},N3=(e,t)=>new G0(e,t)}),V0,id,W0,q0,j0,H0,Gt,M3,D3,_i=M(()=>{"use strict";le(),he(),Xe(),pe(),V0=(e,t)=>{if(!e||e.length!==1)throw new Error("Transpose requires 1 input.");if(t.length!==0&&t.length!==e[0].dims.length)throw new Error(`perm size ${t.length} does not match input rank ${e[0].dims.length}`)},id=(e,t)=>t.length!==0?t:[...new Array(e).keys()].reverse(),W0=(e,t)=>z.sortBasedOnPerm(e,id(e.length,t)),q0=(e,t,r,i)=>{let n=`fn perm(i: ${i.type.indices}) -> ${r.type.indices} {
    var a: ${r.type.indices};`;for(let a=0;a<t;++a)n+=`a[${e[a]}]=i[${a}];`;return n+="return a;}"},j0=(e,t)=>{let r=[],i=[];for(let n=0;n<e.length;++n)e[n]!==1&&r.push(e[n]),e[t[n]]!==1&&i.push(t[n]);return{newShape:r,newPerm:i}},H0=(e,t)=>{let r=0;for(let i=0;i<e.length;++i)if(t[e[i]]!==1){if(e[i]<r)return!1;r=e[i]}return!0},Gt=(e,t)=>{let r=e.dataType,i=e.dims.length,n=id(i,t),a=W0(e.dims,n),s=e.dims,o=a,u=i<2||H0(n,e.dims),d;if(u)return d=y=>{let b=N("input",r,s,4),E=X("output",r,o,4);return`
  ${y.registerUniform("output_size","u32").declareVariables(b,E)}
  ${y.mainStart()}
    ${y.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
    output[global_idx] = input[global_idx];
  }`},{name:"TransposeCopy",shaderCache:{inputDependencies:["type"]},getRunData:()=>{let y=z.size(a);return{outputs:[{dims:a,dataType:e.dataType}],dispatchGroup:{x:Math.ceil(y/64/4)},programUniforms:[{type:12,data:Math.ceil(y/4)}]}},getShaderSource:d};let{newShape:h,newPerm:p}=j0(e.dims,n),f=z.areEqual(p,[2,3,1]),g=z.areEqual(p,[3,1,2]);if(h.length===2||f||g){s=f?[h[0],h[1]*h[2]]:g?[h[0]*h[1],h[2]]:h,o=[s[1],s[0]];let y=16;return d=b=>{let E=N("a",r,s.length),v=X("output",r,o.length);return`
  ${b.registerUniform("output_size","u32").declareVariables(E,v)}
  var<workgroup> tile : array<array<${v.type.value}, ${y+1}>, ${y}>;
  ${b.mainStart([y,y,1])}
    let stride = (uniforms.output_shape[1] - 1) / ${y} + 1;
    let workgroup_id_x = workgroup_index % stride;
    let workgroup_id_y = workgroup_index / stride;
    let input_col = workgroup_id_y * ${y}u + local_id.x;
    let input_row = workgroup_id_x * ${y}u + local_id.y;
    if (input_row < uniforms.a_shape[0] && input_col < uniforms.a_shape[1]) {
      tile[local_id.y][local_id.x] = ${E.getByIndices(`${E.type.indices}(input_row, input_col)`)};
    }
    workgroupBarrier();

    let output_col = workgroup_id_x * ${y}u + local_id.x;
    let output_row = workgroup_id_y * ${y}u + local_id.y;
    if (output_row < uniforms.output_shape[0] && output_col < uniforms.output_shape[1]) {
      ${v.setByIndices(`${v.type.indices}(output_row, output_col)`,"tile[local_id.x][local_id.y]")}
    }
  }`},{name:"TransposeShared",shaderCache:{inputDependencies:["type"]},getRunData:()=>{let b=z.size(a);return{outputs:[{dims:a,dataType:e.dataType}],dispatchGroup:{x:Math.ceil(o[1]/y),y:Math.ceil(o[0]/y)},programUniforms:[{type:12,data:b},...ee(s,o)]}},getShaderSource:d}}return d=y=>{let b=N("a",r,s.length),E=X("output",r,o.length);return`
  ${y.registerUniform("output_size","u32").declareVariables(b,E)}

  ${q0(n,i,b,E)}

  ${y.mainStart()}
    ${y.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}

    let indices = ${E.offsetToIndices("global_idx")};
    let aIndices = perm(indices);

    ${E.setByOffset("global_idx",b.getByIndices("aIndices"))}
  }`},{name:"Transpose",shaderCache:{hint:`${t}`,inputDependencies:["rank"]},getRunData:()=>{let y=z.size(a);return{outputs:[{dims:a,dataType:e.dataType}],dispatchGroup:{x:Math.ceil(y/64)},programUniforms:[{type:12,data:y},...ee(s,o)]}},getShaderSource:d}},M3=(e,t)=>{V0(e.inputs,t.perm),e.compute(Gt(e.inputs[0],t.perm))},D3=e=>Ce({perm:e.perm})}),K0,X0,Y0,Z0,Q0,J0,e2,t2,r2,i2,lr,L3,P3,U3,F3,G3,V3,W3,q3,j3,H3,YE=M(()=>{"use strict";le(),he(),pe(),gc(),_i(),K0={max:"select(bestValue, candidate, candidate > bestValue)",min:"select(bestValue, candidate, candidate < bestValue)",mean:"bestValue + candidate",sum:"bestValue + candidate",prod:"bestValue * candidate",sumSquare:"bestValue + candidate * candidate",logSumExp:"bestValue + exp(candidate)",l1:"bestValue + abs(candidate)",l2:"bestValue + candidate * candidate",logSum:"bestValue + candidate"},X0={max:"select(bestValue, candidate, candidate > bestValue)",min:"select(bestValue, candidate, candidate < bestValue)",mean:"bestValue + candidate",sum:"bestValue + candidate",prod:"bestValue * candidate",sumSquare:"bestValue + candidate",logSumExp:"bestValue + candidate",l1:"bestValue + candidate",l2:"bestValue + candidate",logSum:"bestValue + candidate"},Y0={max:"_A[offset]",min:"_A[offset]",mean:"0",sum:"0",prod:"1",sumSquare:"0",logSumExp:"0",l1:"0",l2:"0",logSum:"0"},Z0={max:"bestValue",min:"bestValue",sum:"bestValue",prod:"bestValue",sumSquare:"bestValue",logSumExp:"log(bestValue)",l1:"bestValue",l2:"sqrt(bestValue)",logSum:"log(bestValue)"},Q0=(e,t)=>{let r=[];for(let i=t-e;i<t;++i)r.push(i);return r},J0=(e,t)=>{let r=[],i=e.length;for(let a=0;a<i;a++)t.indexOf(a)===-1&&r.push(e[a]);let n=t.map(a=>e[a]);return[r,n]},e2=(e,t)=>{let r=e.length+t.length,i=[],n=0;for(let a=0;a<r;a++)t.indexOf(a)===-1?i.push(e[n++]):i.push(1);return i},t2=(e,t)=>{for(let r=0;r<e.length;++r)if(e[e.length-r-1]!==t-1-r)return!1;return!0},r2=(e,t)=>{let r=[];if(!t2(e,t)){for(let i=0;i<t;++i)e.indexOf(i)===-1&&r.push(i);e.forEach(i=>r.push(i))}return r},i2=(e,t,r,i,n,a,s)=>{let o=r[0].dims,u=z.size(a),d=z.size(s),h=N("_A",r[0].dataType,o),p=X("output",n,a),f=64;u===1&&(f=256);let g=`
          var<workgroup> aBestValues : array<f32, ${f}>;
       `,y=b=>`
        ${b.registerUniform("reduceSize","u32").declareVariables(h,p)}
        ${g}
        fn DIV_CEIL(a : u32, b : u32) -> u32 {
          return ((a - 1u) / b + 1u);
         }
         ${b.mainStart(f)}

          let outputIndex = global_idx / ${f};
          let offset = outputIndex * uniforms.reduceSize;

          var bestValue = f32(${Y0[i]});
          let Length = uniforms.reduceSize;
          for (var k = local_idx; k < Length; k = k + ${f}) {
           let candidate = f32(${h.getByOffset("offset + k")});
           bestValue = ${K0[i]};
          }
          aBestValues[local_idx] = bestValue;
          workgroupBarrier();

         var reduceSize = min(Length, ${f}u);
         for (var currentSize = reduceSize / 2u; reduceSize > 1u;
             currentSize = reduceSize / 2u) {
           let interval = DIV_CEIL(reduceSize, 2u);
           if (local_idx < currentSize) {
            let candidate = aBestValues[local_idx + interval];
            bestValue = ${X0[i]};
            aBestValues[local_idx] = bestValue;
           }
           reduceSize = interval;
           workgroupBarrier();
         }

         if (local_idx == 0u) {
          ${p.setByOffset("outputIndex",`${i==="mean"?`${p.type.storage}(bestValue / f32(uniforms.reduceSize))`:`${p.type.storage}(${Z0[i]})`}`)};
         }
        }`;return{name:e,shaderCache:{hint:`${t};${f}`,inputDependencies:["type"]},getShaderSource:y,getRunData:()=>({outputs:[{dims:a,dataType:n}],dispatchGroup:{x:u},programUniforms:[{type:12,data:d}]})}},lr=(e,t,r,i)=>{let n=e.inputs.length===1?r:Vd(e.inputs,r),a=n.axes;a.length===0&&!n.noopWithEmptyAxes&&(a=e.inputs[0].dims.map((g,y)=>y));let s=z.normalizeAxes(a,e.inputs[0].dims.length),o=s,u=e.inputs[0],d=r2(o,e.inputs[0].dims.length);d.length>0&&(u=e.compute(Gt(e.inputs[0],d),{inputs:[0],outputs:[-1]})[0],o=Q0(o.length,u.dims.length));let[h,p]=J0(u.dims,o),f=h;n.keepDims&&(f=e2(h,s)),e.compute(i2(t,n.cacheKey,[u],i,e.inputs[0].dataType,f,p),{inputs:[u]})},L3=(e,t)=>{lr(e,"ReduceMeanShared",t,"mean")},P3=(e,t)=>{lr(e,"ReduceL1Shared",t,"l1")},U3=(e,t)=>{lr(e,"ReduceL2Shared",t,"l2")},F3=(e,t)=>{lr(e,"ReduceLogSumExpShared",t,"logSumExp")},G3=(e,t)=>{lr(e,"ReduceMaxShared",t,"max")},V3=(e,t)=>{lr(e,"ReduceMinShared",t,"min")},W3=(e,t)=>{lr(e,"ReduceProdShared",t,"prod")},q3=(e,t)=>{lr(e,"ReduceSumShared",t,"sum")},j3=(e,t)=>{lr(e,"ReduceSumSquareShared",t,"sumSquare")},H3=(e,t)=>{lr(e,"ReduceLogSumShared",t,"logSum")}}),dr,n2,yo,Vd,cr,a2,s2,o2,u2,l2,d2,c2,h2,p2,f2,hr,K3,X3,Y3,Z3,Q3,J3,e_,t_,r_,i_,gc=M(()=>{"use strict";le(),he(),Xe(),pe(),YE(),dr=e=>{if(!e||e.length===0||e.length>2)throw new Error("Reduce op requires 1 or 2 inputs.");if(e.length===2&&e[1].dims.length!==1)throw new Error("Invalid axes input dims.")},n2=e=>["","",`var value = ${e.getByIndices("input_indices")};`,""],yo=(e,t,r,i,n,a,s=!1,o=!1)=>{let u=[],d=r[0].dims,h=d.length,p=z.normalizeAxes(n,h),f=!o&&p.length===0;d.forEach((b,E)=>{f||p.indexOf(E)>=0?s&&u.push(1):u.push(b)});let g=u.length,y=z.size(u);return{name:e,shaderCache:t,getShaderSource:b=>{let E=[],v=N("_A",r[0].dataType,h),w=X("output",a,g),k=i(v,w,p),T=k[2];for(let I=0,A=0;I<h;I++)f||p.indexOf(I)>=0?(s&&A++,T=`for(var j${I}: u32 = 0; j${I} < ${d[I]}; j${I}++) {
                  ${k[2].includes("last_index")?`let last_index = j${I};`:""}
                  ${v.indicesSet("input_indices",I,`j${I}`)}
                  ${T}
                }`):(E.push(`${v.indicesSet("input_indices",I,w.indicesGet("output_indices",A))};`),A++);return`

        ${b.registerUniform("output_size","u32").declareVariables(v,w)}

        ${b.mainStart()}
          ${b.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
          var input_indices: ${v.type.indices};
          let output_indices = ${w.offsetToIndices("global_idx")};

          ${E.join(`
`)}
          ${k[0]}       // init ops for reduce max/min
          ${k[1]}
          ${T}
          ${k[3]}
          ${k.length===4?w.setByOffset("global_idx","value"):k.slice(4).join(`
`)}
        }`},getRunData:()=>({outputs:[{dims:u,dataType:a}],dispatchGroup:{x:Math.ceil(y/64)},programUniforms:[{type:12,data:y},...ee(d,u)]})}},Vd=(e,t)=>{let r=[];return e[1].dims[0]>0&&e[1].getBigInt64Array().forEach(i=>r.push(Number(i))),Ce({axes:r,keepDims:t.keepDims,noopWithEmptyAxes:t.noopWithEmptyAxes})},cr=(e,t,r,i)=>{let n=e.inputs,a=n.length===1?r:Vd(n,r);e.compute(yo(t,{hint:a.cacheKey,inputDependencies:["rank"]},[n[0]],a.noopWithEmptyAxes&&a.axes.length===0?n2:i,a.axes,n[0].dataType,a.keepDims,a.noopWithEmptyAxes),{inputs:[0]})},a2=(e,t)=>{dr(e.inputs),cr(e,"ReduceLogSum",t,(r,i)=>[`var value = ${i.type.storage}(0);`,"",`value += ${r.getByIndices("input_indices")};`,"value = log(value);"])},s2=(e,t)=>{dr(e.inputs),cr(e,"ReduceL1",t,(r,i)=>[`var value = ${i.type.storage}(0);`,"",`value += abs(${r.getByIndices("input_indices")});`,""])},o2=(e,t)=>{dr(e.inputs),cr(e,"ReduceL2",t,(r,i)=>[`var t = ${i.type.value}(0); var value = ${i.type.value}(0);`,"",`t = ${r.getByIndices("input_indices")}; value += (t * t);`,"value = sqrt(value);"])},u2=(e,t)=>{dr(e.inputs),cr(e,"ReduceLogSumExp",t,(r,i)=>[`var value = ${i.type.storage}(0);`,"",`value += exp(${r.getByIndices("input_indices")});`,"value = log(value);"])},l2=(e,t)=>{dr(e.inputs),cr(e,"ReduceMax",t,(r,i,n)=>{let a=[];for(let s=0;s<r.rank;s++)(n.indexOf(s)>=0||n.length===0)&&a.push(r.indicesSet("input_indices",s,0));return[`${a.join(`
`)}`,`var value = ${r.getByIndices("input_indices")};`,`value = max(value, ${r.getByIndices("input_indices")});`,""]})},d2=(e,t)=>{dr(e.inputs),cr(e,"ReduceMean",t,(r,i,n)=>{let a=1;for(let s=0;s<r.rank;s++)(n.indexOf(s)>=0||n.length===0)&&(a*=e.inputs[0].dims[s]);return["var sum = f32(0);","",`sum += f32(${r.getByIndices("input_indices")});`,`let value = ${i.type.value}(sum / ${a});`]})},c2=(e,t)=>{dr(e.inputs),cr(e,"ReduceMin",t,(r,i,n)=>{let a=[];for(let s=0;s<r.rank;s++)(n.indexOf(s)>=0||n.length===0)&&a.push(`input_indices[${s}] = 0;`);return[`${a.join(`
`)}`,`var value = ${r.getByIndices("input_indices")};`,`value = min(value, ${r.getByIndices("input_indices")});`,""]})},h2=(e,t)=>{dr(e.inputs),cr(e,"ReduceProd",t,(r,i)=>[`var value = ${i.type.storage}(1);`,"",`value *= ${r.getByIndices("input_indices")};`,""])},p2=(e,t)=>{dr(e.inputs),cr(e,"ReduceSum",t,(r,i)=>[`var value = ${i.type.storage}(0);`,"",`value += ${r.getByIndices("input_indices")};`,""])},f2=(e,t)=>{dr(e.inputs),cr(e,"ReduceSumSquare",t,(r,i)=>[`var t = ${i.type.value}(0); var value = ${i.type.value}(0);`,"",`t = ${r.getByIndices("input_indices")}; value += t * t;`,""])},hr=(e,t,r)=>{if(t.length===0)return r;let i=1,n=1;for(let a=0;a<t.length;a++)t.indexOf(a)===-1?i*=e[a]:n*=e[a];return n<32&&i>1024},K3=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?d2(e,t):L3(e,t)},X3=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?s2(e,t):P3(e,t)},Y3=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?o2(e,t):U3(e,t)},Z3=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?u2(e,t):F3(e,t)},Q3=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?l2(e,t):G3(e,t)},J3=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?c2(e,t):V3(e,t)},e_=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?h2(e,t):W3(e,t)},t_=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?p2(e,t):q3(e,t)},r_=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?f2(e,t):j3(e,t)},i_=(e,t)=>{hr(e.inputs[0].dims,t.axes,t.noopWithEmptyAxes)?a2(e,t):H3(e,t)}}),nd,n_,a_,Wd,ZE=M(()=>{"use strict";le(),Xe(),gc(),nd=e=>{if(!e||e.length===0||e.length>2)throw new Error("ArgMinMaxOp op requires 1 or 2 inputs.");if(e[0].dataType!==1)throw new Error("Invalid input type.")},n_=(e,t)=>{nd(e.inputs);let r=(i,n,a)=>{let s=[];for(let o=0;o<i.rank;o++)(a.indexOf(o)>=0||a.length===0)&&s.push(`input_indices[${o}] = 0;`);return[`${s.join(`
`)}`,`var value = ${i.getByIndices("input_indices")};
var best_index : i32 = 0;`,`if (${i.getByIndices("input_indices")} ${t.selectLastIndex>0?"<=":"<"} value) {
         value = ${i.getByIndices("input_indices")};
         best_index = i32(last_index);
       }`,"",n.setByOffset("global_idx","best_index")]};e.compute(yo("ArgMin",{hint:t.cacheKey,inputDependencies:["rank"]},[e.inputs[0]],r,[t.axis],7,t.keepDims),{inputs:[0]})},a_=(e,t)=>{nd(e.inputs);let r=(i,n,a)=>{let s=[];for(let o=0;o<i.rank;o++)(a.indexOf(o)>=0||a.length===0)&&s.push(`input_indices[${o}] = 0;`);return[`${s.join(`
`)}`,`var value = ${i.getByIndices("input_indices")};
var best_index : i32 = 0;`,`if (${i.getByIndices("input_indices")} ${t.selectLastIndex>0?">=":">"} value) {
         value = ${i.getByIndices("input_indices")};
         best_index = i32(last_index);
       }`,"",n.setByOffset("global_idx","best_index")]};e.compute(yo("argMax",{hint:t.cacheKey,inputDependencies:["rank"]},[e.inputs[0]],r,[t.axis],7,t.keepDims),{inputs:[0]})},Wd=e=>Ce(e)}),m2,ro,g2,y2,_2,Ba,w2,s_,yc=M(()=>{"use strict";le(),he(),fc(),pe(),m2=(e,t)=>{let r=e[0],i=e[1],n=e[2],a=e[3],s=e[4],o=e[5];if(s&&o)throw new Error("Attention cannot have both past and attention_bias");if(r.dims.length!==3)throw new Error('Input "input" must have 3 dimensions');let u=r.dims[0],d=r.dims[1],h=r.dims[2];if(n.dims.length!==1)throw new Error('Input "bias" is expected to have 1 dimensions');if(i.dims.length!==2)throw new Error('Input "weights" is expected to have 2 dimensions');if(i.dims[0]!==h)throw new Error("Input 1 dimension 0 should have same length as dimension 2 of input 0");if(n.dims[0]!==i.dims[1])throw new Error('Input "bias" dimension 0 should have same length as dimension 1 of input "weights"');let p=n.dims[0]/3,f=p,g=f;if(t.qkvHiddenSizes.length>0){if(t.qkvHiddenSizes.length!==3)throw new Error("qkv_hidden_sizes attribute should have 3 elements");for(let k of t.qkvHiddenSizes)if(k%t.numHeads!==0)throw new Error("qkv_hidden_sizes should be divisible by num_heads");p=t.qkvHiddenSizes[0],f=t.qkvHiddenSizes[1],g=t.qkvHiddenSizes[2]}let y=d;if(p!==f)throw new Error("qkv_hidden_sizes first element should be same as the second");if(n.dims[0]!==p+f+g)throw new Error('Input "bias" dimension 0 should have same length as sum of Q/K/V hidden sizes');let b=0;if(s){if(f!==g)throw new Error('Input "past" expect k_hidden_size == v_hidden_size');if(s.dims.length!==5)throw new Error('Input "past" must have 5 dimensions');if(s.dims[0]!==2)throw new Error('Input "past" first dimension must be 2');if(s.dims[1]!==u)throw new Error('Input "past" second dimension must be batch_size');if(s.dims[2]!==t.numHeads)throw new Error('Input "past" third dimension must be num_heads');if(s.dims[4]!==f/t.numHeads)throw new Error('Input "past" fifth dimension must be k_hidden_size / num_heads');t.pastPresentShareBuffer||(b=s.dims[3])}let E=y+b,v=-1,w=0;if(a)throw new Error("Mask not supported");if(s)throw new Error("past is not supported");if(o){if(o.dims.length!==4)throw new Error('Input "attention_bias" must have 4 dimensions');if(o.dims[0]!==u||o.dims[1]!==t.numHeads||o.dims[2]!==d||o.dims[3]!==E)throw new Error('Expect "attention_bias" shape (batch_size, num_heads, sequence_length, total_sequence_length)')}return{batchSize:u,sequenceLength:d,pastSequenceLength:b,kvSequenceLength:y,totalSequenceLength:E,maxSequenceLength:v,inputHiddenSize:h,hiddenSize:p,vHiddenSize:g,headSize:Math.floor(p/t.numHeads),vHeadSize:Math.floor(g/t.numHeads),numHeads:t.numHeads,isUnidirectional:!1,pastPresentShareBuffer:!1,maskFilterValue:t.maskFilterValue,maskType:w,scale:t.scale,broadcastResPosBias:!1,passPastInKv:!1,qkvFormat:1}},ro=(e,t,r)=>t&&e?`
      let total_sequence_length_input = u32(${t.getByOffset("0")});
      let present_sequence_length = max(total_sequence_length_input, uniforms.past_sequence_length);
      let is_subsequent_prompt: bool = sequence_length > 1 && sequence_length != total_sequence_length_input;
      let is_first_prompt: bool = is_subsequent_prompt == false && sequence_length == total_sequence_length_input;
      total_sequence_length = u32(${e?.getByOffset("batchIdx")}) + 1;
      var past_sequence_length: u32 = 0;
      if (is_first_prompt == false) {
        past_sequence_length = total_sequence_length - sequence_length;
      }
       `:`
    ${r?"let past_sequence_length = uniforms.past_sequence_length":""};
    let present_sequence_length = total_sequence_length;
    `,g2=(e,t,r,i,n,a,s,o)=>{let u=Ke(s?1:a),d=64,h=a/u;h<d&&(d=32);let p=Math.ceil(a/u/d),f=[{type:12,data:t},{type:12,data:r},{type:12,data:i},{type:12,data:n},{type:12,data:h},{type:12,data:p}],g=ft(e.dataType,u),y=pt(1,u),b=["type"];s&&b.push("type"),o&&b.push("type");let E=v=>{let w=X("x",e.dataType,e.dims,u),k=[w],T=s?N("seq_lens",s.dataType,s.dims):void 0;T&&k.push(T);let I=o?N("total_sequence_length_input",o.dataType,o.dims):void 0;I&&k.push(I);let A=pt(e.dataType),O=[{name:"batch_size",type:"u32"},{name:"num_heads",type:"u32"},{name:"past_sequence_length",type:"u32"},{name:"sequence_length",type:"u32"},{name:"total_sequence_length",type:"u32"},{name:"elements_per_thread",type:"u32"}];return`
  var<workgroup> thread_max: array<f32, ${d}>;
  var<workgroup> thread_sum: array<f32, ${d}>;
  ${v.registerUniforms(O).declareVariables(...k)}
  ${v.mainStart([d,1,1])}
    let batchIdx = workgroup_id.z / uniforms.num_heads;
    let headIdx = workgroup_id.z % uniforms.num_heads;
    let sequence_length = uniforms.sequence_length;
    var total_sequence_length = uniforms.total_sequence_length;
    ${ro(T,I,!1)}
    let local_offset = local_idx * uniforms.elements_per_thread;
    let offset = (global_idx / ${d}) * uniforms.total_sequence_length + local_offset;
    let seq_causal_length = ${s?"u32(past_sequence_length + workgroup_id.y + 1)":"total_sequence_length"};
    var thread_max_vector = ${y}(-3.4028234663852886e+38f);
    for (var i: u32 = 0; i < uniforms.elements_per_thread && i + local_offset < seq_causal_length; i++) {
      thread_max_vector = max(${y}(x[offset + i]), thread_max_vector);
    }
    thread_max[local_idx] = ${(()=>{switch(u){case 1:return"thread_max_vector";case 2:return"max(thread_max_vector.x, thread_max_vector.y)";case 4:return"max(max(thread_max_vector.x, thread_max_vector.y), max(thread_max_vector.z, thread_max_vector.w))";default:throw new Error(`Unsupported components: ${u}`)}})()};
    workgroupBarrier();

    var max_value =  f32(-3.4028234663852886e+38f);
    for (var i = 0u; i < ${d}; i++) {
      max_value = max(thread_max[i], max_value);
    }

    var sum_vector = ${y}(0);
    for (var i: u32 = 0; i < uniforms.elements_per_thread && i + local_offset < seq_causal_length; i++) {
      sum_vector += exp(${y}(x[offset + i]) - max_value);
    }
    thread_sum[local_idx] = ${(()=>{switch(u){case 1:return"sum_vector";case 2:return"sum_vector.x + sum_vector.y";case 4:return"sum_vector.x + sum_vector.y + sum_vector.z + sum_vector.w";default:throw new Error(`Unsupported components: ${u}`)}})()};
    workgroupBarrier();

    var sum: f32 = 0;
    for (var i = 0u; i < ${d}; i++) {
      sum += thread_sum[i];
    }

    if (sum == 0) {
      for (var i: u32 = 0; i < uniforms.elements_per_thread && i + local_offset < seq_causal_length; i++) {
        x[offset + i] = ${w.type.value}(${A}(1.0) / ${A}(seq_causal_length));
      }
    } else {
      for (var i: u32 = 0; i < uniforms.elements_per_thread && i + local_offset < seq_causal_length; i++) {
        var f32input = ${y}(x[offset + i]);
        x[offset + i] = ${w.type.value}(exp(f32input - max_value) / sum);
      }
    }
      ${s?`
        for (var total_seq_id: u32 = seq_causal_length; total_seq_id + local_offset < uniforms.total_sequence_length; total_seq_id++) {
          x[offset + total_seq_id] = ${w.type.value}(${A}(0));
        }`:""};
  }`};return{name:"AttentionProbsSoftmax",shaderCache:{hint:`${d};${g};${u}`,inputDependencies:b},getShaderSource:E,getRunData:()=>({outputs:[],dispatchGroup:{x:1,y:n,z:t*r},programUniforms:f})}},y2=(e,t,r,i,n,a,s,o,u)=>{let d=s+a.kvSequenceLength,h=[a.batchSize,a.numHeads,a.sequenceLength,d],p=e>1&&i,f=a.kvNumHeads?a.kvNumHeads:a.numHeads,g=p?[a.batchSize,f,d,a.headSize]:void 0,y=a.nReps?a.nReps:1,b=a.scale===0?1/Math.sqrt(a.headSize):a.scale,E=Ke(a.headSize),v=a.headSize/E,w=12,k={x:Math.ceil(d/w),y:Math.ceil(a.sequenceLength/w),z:a.batchSize*a.numHeads},T=[{type:12,data:a.sequenceLength},{type:12,data:v},{type:12,data:d},{type:12,data:a.numHeads},{type:12,data:a.headSize},{type:1,data:b},{type:12,data:s},{type:12,data:a.kvSequenceLength},{type:12,data:y}],I=p&&i&&z.size(i.dims)>0,A=["type","type"];I&&A.push("type"),n&&A.push("type"),o&&A.push("type"),u&&A.push("type");let O=[{dims:h,dataType:t.dataType,gpuDataType:0}];p&&O.push({dims:g,dataType:t.dataType,gpuDataType:0});let x=D=>{let V=N("q",t.dataType,t.dims,E),te=N("key",r.dataType,r.dims,E),Y=[V,te];if(I){let oe=N("past_key",i.dataType,i.dims,E);Y.push(oe)}n&&Y.push(N("attention_bias",n.dataType,n.dims));let ie=o?N("seq_lens",o.dataType,o.dims):void 0;ie&&Y.push(ie);let ne=u?N("total_sequence_length_input",u.dataType,u.dims):void 0;ne&&Y.push(ne);let R=X("output",t.dataType,h),F=[R];p&&F.push(X("present_key",t.dataType,g,E));let P=pt(1,E),we=[{name:"M",type:"u32"},{name:"K",type:"u32"},{name:"N",type:"u32"},{name:"num_heads",type:"u32"},{name:"head_size",type:"u32"},{name:"alpha",type:"f32"},{name:"past_sequence_length",type:"u32"},{name:"kv_sequence_length",type:"u32"},{name:"n_reps",type:"u32"}];return`
  const TILE_SIZE = ${w}u;

  var<workgroup> tileQ: array<${V.type.storage}, ${w*w}>;
  var<workgroup> tileK: array<${V.type.storage}, ${w*w}>;
  ${D.registerUniforms(we).declareVariables(...Y,...F)}
  ${D.mainStart([w,w,1])}
    // x holds the N and y holds the M
    let headIdx = workgroup_id.z % uniforms.num_heads;
    let kvHeadIdx = ${y===1?"headIdx":"headIdx / uniforms.n_reps"};
    let kv_num_heads = ${y===1?"uniforms.num_heads":"uniforms.num_heads / uniforms.n_reps"};
    let batchIdx = workgroup_id.z / uniforms.num_heads;
    let m = workgroup_id.y * TILE_SIZE;
    let n = workgroup_id.x * TILE_SIZE;
    let sequence_length = uniforms.M;
    var total_sequence_length = uniforms.N;
    ${ro(ie,ne,!0)}
    let absKvHeadIdx = batchIdx * kv_num_heads + kvHeadIdx;
    let qOffset = workgroup_id.z * uniforms.M * uniforms.K + m * uniforms.K;
    ${I&&p?"let pastKeyOffset = absKvHeadIdx * uniforms.past_sequence_length * uniforms.K;":""};
    let kOffset = absKvHeadIdx * uniforms.kv_sequence_length * uniforms.K;
    ${p?"let presentKeyOffset = absKvHeadIdx * uniforms.N * uniforms.K;":""}
    var value = ${P}(0);
    for (var w: u32 = 0u; w < uniforms.K; w += TILE_SIZE) {
      if (global_id.y < uniforms.M && w + local_id.x < uniforms.K) {
        tileQ[TILE_SIZE * local_id.y + local_id.x] = q[qOffset + local_id.y * uniforms.K + w + local_id.x];
      }
      if (n + local_id.y < uniforms.N && w + local_id.x < uniforms.K) {
        var idx = TILE_SIZE * local_id.y + local_id.x;
      ${I&&p?`
              if (n + local_id.y < past_sequence_length) {
                tileK[idx] = past_key[pastKeyOffset + (n + local_id.y) * uniforms.K + w + local_id.x];
              } else if (n + local_id.y - past_sequence_length < uniforms.kv_sequence_length) {
                tileK[idx] = key[kOffset + (n + local_id.y - past_sequence_length) * uniforms.K + w + local_id.x];
              }`:`
          if (n + local_id.y < uniforms.kv_sequence_length) {
            tileK[idx] = key[kOffset + (n + local_id.y) * uniforms.K + w + local_id.x];
          }`}
      ${p?`if (n + local_id.y < present_sequence_length) {
        present_key[presentKeyOffset + (n + local_id.y) * uniforms.K + w + local_id.x] = tileK[idx];
      }`:""}
      }
      workgroupBarrier();

      for (var k: u32 = 0u; k < TILE_SIZE && w+k < uniforms.K; k++) {
          value += ${P}(tileQ[TILE_SIZE * local_id.y + k] * tileK[TILE_SIZE * local_id.x + k]);
      }

      workgroupBarrier();
    }

    if (global_id.y < uniforms.M && global_id.x < total_sequence_length) {
      let headOffset = workgroup_id.z * uniforms.M * uniforms.N;
      let outputIdx = headOffset + global_id.y * uniforms.N + global_id.x;
      var sum: f32 = ${(()=>{switch(E){case 1:return"value";case 2:return"value.x + value.y";case 4:return"value.x + value.y + value.z + value.w";default:throw new Error(`Unsupported components: ${E}`)}})()};
        output[outputIdx] = ${R.type.value} (sum * uniforms.alpha) + ${n?"attention_bias[outputIdx]":"0.0"};
    }
  }`};return{name:"AttentionProbs",shaderCache:{hint:`${E};${n!==void 0};${i!==void 0};${e}`,inputDependencies:A},getRunData:()=>({outputs:O,dispatchGroup:k,programUniforms:T}),getShaderSource:x}},_2=(e,t,r,i,n,a,s=void 0,o=void 0)=>{let u=a+n.kvSequenceLength,d=n.nReps?n.nReps:1,h=n.vHiddenSize*d,p=e>1&&i,f=n.kvNumHeads?n.kvNumHeads:n.numHeads,g=p?[n.batchSize,f,u,n.headSize]:void 0,y=[n.batchSize,n.sequenceLength,h],b=12,E={x:Math.ceil(n.vHeadSize/b),y:Math.ceil(n.sequenceLength/b),z:n.batchSize*n.numHeads},v=[{type:12,data:n.sequenceLength},{type:12,data:u},{type:12,data:n.vHeadSize},{type:12,data:n.numHeads},{type:12,data:n.headSize},{type:12,data:h},{type:12,data:a},{type:12,data:n.kvSequenceLength},{type:12,data:d}],w=p&&i&&z.size(i.dims)>0,k=["type","type"];w&&k.push("type"),s&&k.push("type"),o&&k.push("type");let T=[{dims:y,dataType:t.dataType,gpuDataType:0}];p&&T.push({dims:g,dataType:t.dataType,gpuDataType:0});let I=A=>{let O=N("probs",t.dataType,t.dims),x=N("v",r.dataType,r.dims),D=[O,x];w&&D.push(N("past_value",i.dataType,i.dims));let V=s?N("seq_lens",s.dataType,s.dims):void 0;s&&D.push(V);let te=o?N("total_sequence_length_input",o.dataType,o.dims):void 0;o&&D.push(te);let Y=[X("output",t.dataType,y)];p&&Y.push(X("present_value",t.dataType,g));let ie=[{name:"M",type:"u32"},{name:"K",type:"u32"},{name:"N",type:"u32"},{name:"num_heads",type:"u32"},{name:"head_size",type:"u32"},{name:"v_hidden_size",type:"u32"},{name:"past_sequence_length",type:"u32"},{name:"kv_sequence_length",type:"u32"},{name:"n_reps",type:"u32"}];return`
  const TILE_SIZE = ${b}u;
  var<workgroup> tileQ: array<${O.type.value}, ${b*b}>;
  var<workgroup> tileV: array<${O.type.value}, ${b*b}>;
  ${A.registerUniforms(ie).declareVariables(...D,...Y)}
  ${A.mainStart([b,b,1])}
   let headIdx = workgroup_id.z % uniforms.num_heads;
   let batchIdx = workgroup_id.z / uniforms.num_heads;
   let kvHeadIdx = ${d===1?"headIdx":"headIdx / uniforms.n_reps"};
   let kv_num_heads = ${d===1?"uniforms.num_heads":"uniforms.num_heads / uniforms.n_reps"};
   let m = global_id.y;
   let n = global_id.x;
   let sequence_length = uniforms.M;
   var total_sequence_length = uniforms.K;
   ${ro(V,te,!0)}
   let offsetA = workgroup_id.z * uniforms.M * uniforms.K + m * uniforms.K;
   let absKvHeadIdx = batchIdx * kv_num_heads + kvHeadIdx; // kvHeadIdx is relative to the batch
   ${w&&p?"let pastValueOffset = absKvHeadIdx * uniforms.N * uniforms.past_sequence_length + n;":""};
   let vOffset = absKvHeadIdx * uniforms.N * uniforms.kv_sequence_length + n;
   ${p?"let presentValueOffset = absKvHeadIdx * uniforms.N * uniforms.K + n;":""}
   var value = ${O.type.storage}(0);
   for (var w: u32 = 0u; w < uniforms.K; w += TILE_SIZE) {
      if (m < uniforms.M && w + local_id.x < uniforms.K) {
        tileQ[TILE_SIZE * local_id.y + local_id.x] = probs[offsetA + w + local_id.x];
      }
      if (n < uniforms.N && w + local_id.y < uniforms.K) {
        var idx = TILE_SIZE * local_id.y + local_id.x;
        ${w&&p?`
        if (w + local_id.y < past_sequence_length) {
          tileV[idx] = past_value[pastValueOffset + (w + local_id.y) * uniforms.N];
        } else if (w + local_id.y - past_sequence_length < uniforms.kv_sequence_length) {
          tileV[idx] = v[vOffset + (w + local_id.y - past_sequence_length) * uniforms.N];
        }
      `:`
            if (w + local_id.y < uniforms.kv_sequence_length) {
              tileV[idx] = v[vOffset + (w + local_id.y) * uniforms.N];
            }`}
        ${p?`
            if (w + local_id.y < present_sequence_length) {
          present_value[presentValueOffset + (w + local_id.y) * uniforms.N] = tileV[idx];
        }`:""}
      }
     workgroupBarrier();
     for (var k: u32 = 0u; k < TILE_SIZE && w+k < total_sequence_length; k++) {
       value += tileQ[TILE_SIZE * local_id.y + k] * tileV[TILE_SIZE * k + local_id.x];
     }
     workgroupBarrier();
   }

   // we need to transpose output from BNSH_v to BSND_v
   if (m < uniforms.M && n < uniforms.N) {
     let outputIdx = batchIdx * uniforms.M * uniforms.v_hidden_size + m * uniforms.v_hidden_size
       + headIdx * uniforms.N + n;
     output[outputIdx] = value;
   }
  }`};return{name:"AttentionScore",shaderCache:{hint:`${i!==void 0};${e}`,inputDependencies:k},getRunData:()=>({outputs:T,dispatchGroup:E,programUniforms:v}),getShaderSource:I}},Ba=(e,t,r,i,n,a,s,o,u,d,h=void 0,p=void 0)=>{let f=Math.min(e.outputCount,1+(s?1:0)+(o?1:0)),g=f>1?s:void 0,y=f>1?o:void 0,b=f>1?d.pastSequenceLength:0,E=b+d.kvSequenceLength,v=u&&z.size(u.dims)>0?u:void 0,w=[t,r];g&&z.size(g.dims)>0&&w.push(g),v&&w.push(v),h&&w.push(h),p&&w.push(p);let k=e.compute(y2(f,t,r,g,v,d,b,h,p),{inputs:w,outputs:f>1?[-1,1]:[-1]})[0];e.compute(g2(k,d.batchSize,d.numHeads,b,d.sequenceLength,E,h,p),{inputs:h&&p?[k,h,p]:[k],outputs:[]});let T=[k,i];y&&z.size(y.dims)>0&&T.push(y),h&&T.push(h),p&&T.push(p),e.compute(_2(f,k,i,y,d,b,h,p),{inputs:T,outputs:f>1?[0,2]:[0]})},w2=(e,t)=>{let r=[t.batchSize,t.numHeads,t.sequenceLength,t.headSize],i=t.sequenceLength,n=t.inputHiddenSize,a=t.headSize,s=12,o={x:Math.ceil(t.headSize/s),y:Math.ceil(t.sequenceLength/s),z:t.batchSize*t.numHeads},u=[e.inputs[0],e.inputs[1],e.inputs[2]],d=[{type:12,data:i},{type:12,data:n},{type:12,data:a},{type:12,data:t.numHeads},{type:12,data:t.headSize},{type:12,data:t.hiddenSize},{type:12,data:t.hiddenSize+t.hiddenSize+t.vHiddenSize}],h=p=>{let f=X("output_q",u[0].dataType,r),g=X("output_k",u[0].dataType,r),y=X("output_v",u[0].dataType,r),b=N("input",u[0].dataType,u[0].dims),E=N("weight",u[1].dataType,u[1].dims),v=N("bias",u[2].dataType,u[2].dims),w=b.type.storage,k=[{name:"M",type:"u32"},{name:"K",type:"u32"},{name:"N",type:"u32"},{name:"num_heads",type:"u32"},{name:"head_size",type:"u32"},{name:"hidden_size",type:"u32"},{name:"ldb",type:"u32"}];return`
  const TILE_SIZE = ${s}u;
  var<workgroup> tileInput: array<${w}, ${s*s}>;
  var<workgroup> tileWeightQ: array<${w}, ${s*s}>;
  var<workgroup> tileWeightK: array<${w}, ${s*s}>;
  var<workgroup> tileWeightV: array<${w}, ${s*s}>;
  ${p.registerUniforms(k).declareVariables(b,E,v,f,g,y)}
  ${p.mainStart([s,s,1])}
    let batchIndex = workgroup_id.z / uniforms.num_heads;
    let headNumber = workgroup_id.z % uniforms.num_heads;
    let m = global_id.y;
    let n = global_id.x;

    let inputOffset = batchIndex * (uniforms.M * uniforms.K) + m * uniforms.K;
    let biasOffsetQ = headNumber * uniforms.head_size;
    let biasOffsetK = uniforms.hidden_size + biasOffsetQ;
    let biasOffsetV = uniforms.hidden_size + biasOffsetK;

    var valueQ = ${w}(0);
    var valueK = ${w}(0);
    var valueV = ${w}(0);
    for (var w: u32 = 0u; w < uniforms.K; w += TILE_SIZE) {
      if (m < uniforms.M && w + local_id.x < uniforms.K) {
        tileInput[TILE_SIZE * local_id.y + local_id.x] = input[inputOffset + w + local_id.x];
      }
      if (n < uniforms.N && w + local_id.y < uniforms.K) {
        let offset = n + (w + local_id.y) * uniforms.ldb;
        tileWeightQ[TILE_SIZE * local_id.y + local_id.x] = weight[biasOffsetQ + offset];
        tileWeightK[TILE_SIZE * local_id.y + local_id.x] = weight[biasOffsetK + offset];
        tileWeightV[TILE_SIZE * local_id.y + local_id.x] = weight[biasOffsetV + offset];
      }
      workgroupBarrier();
      for (var k: u32 = 0u; k<TILE_SIZE && w+k < uniforms.K; k++) {
        let inputTileOffset = TILE_SIZE * local_id.y + k;
        let weightTileOffset = TILE_SIZE * k + local_id.x;
        valueQ += tileInput[inputTileOffset] * tileWeightQ[weightTileOffset];
        valueK += tileInput[inputTileOffset] * tileWeightK[weightTileOffset];
        valueV += tileInput[inputTileOffset] * tileWeightV[weightTileOffset];
      }

      workgroupBarrier();
    }

    let headOffset = (m * uniforms.N + n) % uniforms.head_size;
    valueQ += bias[headOffset + biasOffsetQ];
    valueK += bias[headOffset + biasOffsetK];
    valueV += bias[headOffset + biasOffsetV];

    let offset = workgroup_id.z * uniforms.M * uniforms.N;
    if (m < uniforms.M && n < uniforms.N) {
      let outputIdx = offset + m * uniforms.N + n;
      output_q[outputIdx] = valueQ;
      output_k[outputIdx] = valueK;
      output_v[outputIdx] = valueV;
    }
  }`};return e.compute({name:"AttentionPrepare",shaderCache:{inputDependencies:["type","type","type"]},getRunData:()=>({outputs:[{dims:r,dataType:e.inputs[0].dataType,gpuDataType:0},{dims:r,dataType:e.inputs[0].dataType,gpuDataType:0},{dims:r,dataType:e.inputs[0].dataType,gpuDataType:0}],dispatchGroup:o,programUniforms:d}),getShaderSource:h},{inputs:u,outputs:[-1,-1,-1]})},s_=(e,t)=>{let r=m2(e.inputs,t),[i,n,a]=w2(e,r);return Ba(e,i,n,a,e.inputs[4],void 0,void 0,void 0,e.inputs[5],r)}}),v2,b2,$2,o_,QE=M(()=>{"use strict";Vt(),le(),he(),Xe(),pe(),v2=(e,t)=>{if(!e||e.length!==5)throw new Error("BatchNormalization requires 5 inputs");let r=(i,n,a)=>{let s=n.length;if(s!==i.length)throw new Error(`${a}: num dimensions != ${s}`);n.forEach((o,u)=>{if(o!==i[u])throw new Error(`${a}: dim[${u}] do not match`)})};if(e[0].dims.length>1){let i=t.format==="NHWC"?t.spatial?e[0].dims.slice(-1):e[0].dims.slice(-1).concat(e[0].dims.slice(1,e[0].dims.length-1)):e[0].dims.slice(1,t.spatial?2:void 0);r(e[1].dims,i,"Invalid input scale"),r(e[2].dims,i,"Invalid input B"),r(e[3].dims,i,"Invalid input mean"),r(e[4].dims,i,"Invalid input var")}else r(e[1].dims,[1],"Invalid input scale"),r(e[2].dims,[1],"Invalid input B"),r(e[3].dims,[1],"Invalid input mean"),r(e[4].dims,[1],"Invalid input var")},b2=(e,t)=>{let{epsilon:r,spatial:i,format:n}=t,a=e[0].dims,s=i?Ke(a[a.length-1]):1,o=n==="NHWC"&&a.length>1?s:1,u=z.size(a)/s,d=i,h=d?a.length:a,p=N("x",e[0].dataType,e[0].dims,s),f=N("scale",e[1].dataType,e[1].dims,o),g=N("bias",e[2].dataType,e[2].dims,o),y=N("inputMean",e[3].dataType,e[3].dims,o),b=N("inputVar",e[4].dataType,e[4].dims,o),E=X("y",e[0].dataType,h,s),v=()=>{let k="";if(i)k=`let cOffset = ${a.length===1?"0u":n==="NHWC"?`outputIndices[${a.length-1}] / ${s}`:"outputIndices[1]"};`;else if(n==="NCHW")k=`
            ${E.indicesSet("outputIndices","0","0")}
            let cOffset = ${E.indicesToOffset("outputIndices")};`;else{k=`var cIndices = ${f.type.indices}(0);
                       cIndices[0] = outputIndices[${a.length-1}];`;for(let T=1;T<f.rank;T++)k+=`cIndices[${T}] = outputIndices[${T}];`;k+=`let cOffset = ${f.indicesToOffset("cIndices")};`}return k},w=k=>`
  const epsilon = ${r};
  ${k.registerUniform("outputSize","u32").declareVariables(p,f,g,y,b,E)}
  ${k.mainStart()}
  ${k.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}
    var outputIndices = ${E.offsetToIndices(`global_idx * ${s}`)};
    ${v()}
    let scale = ${f.getByOffset("cOffset")};
    let bias = ${g.getByOffset("cOffset")};
    let inputMean = ${y.getByOffset("cOffset")};
    let inputVar = ${b.getByOffset("cOffset")};
    let x = ${p.getByOffset("global_idx")};
    let value = (x - inputMean) * inverseSqrt(inputVar + epsilon) * scale + bias;
    ${E.setByOffset("global_idx","value")}
  }`;return{name:"BatchNormalization",shaderCache:{hint:`${t.epsilon}_${t.format}_${i}_${s}`,inputDependencies:d?["rank","type","type","type","type"]:void 0},getShaderSource:w,getRunData:()=>({outputs:[{dims:e[0].dims,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(u/64)},programUniforms:d?[{type:12,data:u},...ee(a)]:[{type:12,data:u}]})}},$2=e=>Ce(e),o_=(e,t)=>{let{inputs:r,outputCount:i}=e,n=$2({...t,outputCount:i});if(Le.webgpu.validateInputContent&&v2(r,n),t.trainingMode)throw new Error("BatchNormalization trainingMode is not supported yet.");e.compute(b2(r,n))}}),x2,E2,u_,JE=M(()=>{"use strict";he(),pe(),x2=e=>{if(e[0].dims.length!==3)throw new Error("input should have 3 dimensions");if(![320,640,1280].includes(e[0].dims[2]))throw new Error("number of channels should be 320, 640 or 1280");if(e[1].dims.length!==1)throw new Error("bias is expected to have 1 dimensions");if(e[0].dims[2]!==e[1].dims[0])throw new Error("last dimension of input and bias are not the same")},E2=e=>{let t=e[0].dims,r=e[0].dims[2],i=z.size(t)/4,n=e[0].dataType,a=N("input",n,t,4),s=N("bias",n,[r],4),o=N("residual",n,t,4),u=X("output",n,t,4);return{name:"BiasAdd",getRunData:()=>({outputs:[{dims:t,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(i/64)}}),getShaderSource:d=>`
  const channels = ${r}u / 4;
  ${d.declareVariables(a,s,o,u)}

  ${d.mainStart()}
    ${d.guardAgainstOutOfBoundsWorkgroupSizes(i)}
    let value = ${a.getByOffset("global_idx")}
      + ${s.getByOffset("global_idx % channels")} + ${o.getByOffset("global_idx")};
    ${u.setByOffset("global_idx","value")}
  }`}},u_=e=>{x2(e.inputs),e.compute(E2(e.inputs))}}),k2,Te,l_,d_,c_,h_,p_,f_,m_,g_,y_,T2,__,w_,v_,b_,Ca,$_,ho,x_,E_,k_,T_,S_,I_,A_,C_,O_,R_,z_,B_,N_,M_,D_,L_,P_,ad,U_,qd,jd,F_,G_,V_,S2,I2,W_,_c=M(()=>{"use strict";le(),he(),Xe(),pe(),k2=(e,t,r,i,n,a,s)=>{let o=Math.ceil(t/4),u="";typeof n=="string"?u=`${n}(a)`:u=n("a");let d=N("inputData",r,[o],4),h=X("outputData",i,[o],4),p=[{name:"vec_size",type:"u32"}];return s&&p.push(...s),`
      ${e.registerUniforms(p).declareVariables(d,h)}

  ${a??""}

  ${e.mainStart()}
    ${e.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.vec_size")}

    let a = ${d.getByOffset("global_idx")};
    ${h.setByOffset("global_idx",u)}
  }`},Te=(e,t,r,i,n,a=e.dataType,s,o)=>{let u=[{type:12,data:Math.ceil(z.size(e.dims)/4)}];return s&&u.push(...s),{name:t,shaderCache:{hint:n,inputDependencies:["type"]},getShaderSource:d=>k2(d,z.size(e.dims),e.dataType,a,r,i,o),getRunData:d=>({outputs:[{dims:e.dims,dataType:a}],dispatchGroup:{x:Math.ceil(z.size(d[0].dims)/64/4)},programUniforms:u})}},l_=e=>{e.compute(Te(e.inputs[0],"Abs","abs"))},d_=e=>{e.compute(Te(e.inputs[0],"Acos","acos"))},c_=e=>{e.compute(Te(e.inputs[0],"Acosh","acosh"))},h_=e=>{e.compute(Te(e.inputs[0],"Asin","asin"))},p_=e=>{e.compute(Te(e.inputs[0],"Asinh","asinh"))},f_=e=>{e.compute(Te(e.inputs[0],"Atan","atan"))},m_=e=>{e.compute(Te(e.inputs[0],"Atanh","atanh"))},g_=e=>Ce(e),y_=(e,t)=>{let r;switch(t.to){case 10:r="vec4<f16>";break;case 1:r="vec4<f32>";break;case 12:r="vec4<u32>";break;case 6:r="vec4<i32>";break;case 9:r="vec4<bool>";break;default:throw new RangeError(`not supported type (specified in attribute 'to' from 'Cast' operator): ${t.to}`)}e.compute(Te(e.inputs[0],"Cast",r,void 0,t.cacheKey,t.to))},T2=e=>{let t,r,i=e.length>=2&&e[1].data!==0,n=e.length>=3&&e[2].data!==0;switch(e[0].dataType){case 1:t=i?e[1].getFloat32Array()[0]:-34028234663852886e22,r=n?e[2].getFloat32Array()[0]:34028234663852886e22;break;case 10:t=i?e[1].getUint16Array()[0]:64511,r=n?e[2].getUint16Array()[0]:31743;break;default:throw new Error("Unsupport data type")}return Ce({min:t,max:r})},__=(e,t)=>{let r=t||T2(e.inputs),i=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"Clip",n=>`clamp(${n}, vec4<${i}>(uniforms.min), vec4<${i}>(uniforms.max))`,void 0,r.cacheKey,void 0,[{type:e.inputs[0].dataType,data:r.min},{type:e.inputs[0].dataType,data:r.max}],[{name:"min",type:i},{name:"max",type:i}]),{inputs:[0]})},w_=e=>{e.compute(Te(e.inputs[0],"Ceil","ceil"))},v_=e=>{e.compute(Te(e.inputs[0],"Cos","cos"))},b_=e=>{e.compute(Te(e.inputs[0],"Cosh","cosh"))},Ca=e=>Ce(e),$_=(e,t)=>{let r=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"Elu",i=>`elu_vf32(${i})`,`
  const elu_alpha_ = ${r}(${t.alpha});

  fn elu_f32(a: ${r}) -> ${r} {
  return select((exp(a) - 1.0) * elu_alpha_, a, a >= 0.0);
  }

  fn elu_vf32(v: vec4<${r}>) -> vec4<${r}> {
  return vec4(elu_f32(v.x), elu_f32(v.y), elu_f32(v.z), elu_f32(v.w));
  }`,t.cacheKey))},ho=(e="f32")=>`
const r0: ${e} = 0.3275911;
const r1: ${e} = 0.254829592;
const r2: ${e} = -0.284496736;
const r3: ${e} = 1.421413741;
const r4: ${e} = -1.453152027;
const r5: ${e} = 1.061405429;

fn erf_vf32(v: vec4<${e}>) -> vec4<${e}> {
  let absv = abs(v);
  let x = 1.0 / (1.0 + r0 * absv);
  return sign(v) * (1.0 - ((((r5 * x + r4) * x + r3) * x + r2) * x + r1) * x * exp(-absv * absv));
}`,x_=e=>{let t=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"Erf",r=>`erf_vf32(${r})`,ho(t)))},E_=e=>{e.compute(Te(e.inputs[0],"Exp","exp"))},k_=e=>{e.compute(Te(e.inputs[0],"Floor","floor"))},T_=e=>{let t=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"Gelu",r=>`0.5 * ${r} * (1.0 + erf_vf32(${r} * 0.7071067811865475))`,ho(t)))},S_=(e,t)=>{let r=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"LeakyRelu",i=>`select(leaky_relu_alpha_ * ${i}, ${i}, ${i} >= vec4<${r}>(0.0))`,`const leaky_relu_alpha_ = ${r}(${t.alpha});`,t.cacheKey))},I_=e=>{e.compute(Te(e.inputs[0],"Not",t=>`!${t}`))},A_=e=>{e.compute(Te(e.inputs[0],"Neg",t=>`-${t}`))},C_=e=>{e.compute(Te(e.inputs[0],"Reciprocal",t=>`1.0/${t}`))},O_=e=>{let t=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"Relu",r=>`select(vec4<${t}>(0.0), ${r}, ${r} > vec4<${t}>(0.0))`))},R_=e=>{e.compute(Te(e.inputs[0],"Sigmoid",t=>`(1.0 / (1.0 + exp(-${t})))`))},z_=e=>Ce(e),B_=(e,t)=>{let r=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"HardSigmoid",i=>`max(vec4<${r}>(0.0), min(vec4<${r}>(1.0), ${t.alpha} * ${i} + vec4<${r}>(${t.beta})))`,void 0,t.cacheKey))},N_=e=>{let t=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"HardSwish",r=>`${r} * max(vec4<${t}>(0.0), min(vec4<${t}>(1.0), vec4<${t}>(${t}(1.0 / 6.0)) * ${r} + vec4<${t}>(0.5)))`))},M_=e=>{e.compute(Te(e.inputs[0],"Sin","sin"))},D_=e=>{e.compute(Te(e.inputs[0],"Sinh","sinh"))},L_=e=>{e.compute(Te(e.inputs[0],"Sqrt","sqrt"))},P_=e=>{e.compute(Te(e.inputs[0],"Tan","tan"))},ad=e=>`sign(${e}) * (1 - exp(-2 * abs(${e}))) / (1 + exp(-2 * abs(${e})))`,U_=e=>{e.compute(Te(e.inputs[0],"Tanh",ad))},qd=(e="f32")=>`
const fast_gelu_a: ${e} = 0.5;
const fast_gelu_b: ${e} = 0.7978845608028654;
const fast_gelu_c: ${e} = 0.035677408136300125;

fn tanh_v(v: vec4<${e}>) -> vec4<${e}> {
  return ${ad("v")};
}
`,jd=e=>`(fast_gelu_a + fast_gelu_a * tanh_v(${e} * (fast_gelu_c * ${e} * ${e} + fast_gelu_b))) * ${e}`,F_=e=>{let t=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"FastGelu",jd,qd(t),void 0,e.inputs[0].dataType))},G_=(e,t)=>{let r=pt(e.inputs[0].dataType);return e.compute(Te(e.inputs[0],"ThresholdedRelu",i=>`select(vec4<${r}>(0.0), ${i}, ${i} > thresholded_relu_alpha_)`,`const thresholded_relu_alpha_ = vec4<${r}>(${t.alpha});`,t.cacheKey)),0},V_=e=>{e.compute(Te(e.inputs[0],"Log","log"))},S2=(e,t)=>`
const alpha = vec4<${e}>(${t});
const one = ${e}(1.0);
const zero = ${e}(0.0);

fn quick_gelu_impl(x: vec4<${e}>) -> vec4<${e}> {
  let v = x *alpha;
  var x1 : vec4<${e}>;
  for (var i = 0; i < 4; i = i + 1) {
    if (v[i] >= zero) {
      x1[i] = one / (one + exp(-v[i]));
    } else {
      x1[i] = one - one / (one + exp(v[i]));
    }
  }
  return x * x1;
}
`,I2=e=>`quick_gelu_impl(${e})`,W_=(e,t)=>{let r=pt(e.inputs[0].dataType);e.compute(Te(e.inputs[0],"QuickGelu",I2,S2(r,t.alpha),t.cacheKey,e.inputs[0].dataType))}}),A2,C2,q_,e6=M(()=>{"use strict";he(),pe(),_c(),A2=e=>{if(e[0].dims.length!==3)throw new Error("input should have 3 dimensions");if(![2560,5120,10240].includes(e[0].dims[2]))throw new Error("hidden state should be 2560, 5120 or 10240");if(e[1].dims.length!==1)throw new Error("bias is expected to have 1 dimensions");if(e[0].dims[2]!==e[1].dims[0])throw new Error("last dimension of input and bias are not the same")},C2=e=>{let t=e[0].dims.slice();t[2]=t[2]/2;let r=N("input",e[0].dataType,e[0].dims,4),i=N("bias",e[0].dataType,[e[0].dims[2]],4),n=X("output",e[0].dataType,t,4),a=z.size(t)/4,s=ft(e[0].dataType);return{name:"BiasSplitGelu",getRunData:()=>({outputs:[{dims:t,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(a/64)}}),getShaderSource:o=>`
  const M_SQRT2 = sqrt(2.0);
  const halfChannels = ${e[0].dims[2]/4/2}u;

  ${o.declareVariables(r,i,n)}

  ${ho(s)}

  ${o.mainStart()}
    ${o.guardAgainstOutOfBoundsWorkgroupSizes(a)}
    let biasIdx = global_idx % halfChannels;
    let batchIndex = global_idx / halfChannels;
    let inputOffset = biasIdx + batchIndex * halfChannels * 2;
    let valueLeft = input[inputOffset] + bias[biasIdx];
    let valueRight = input[inputOffset + halfChannels] + bias[biasIdx + halfChannels];
    let geluRight = valueRight * 0.5 * (erf_vf32(valueRight / M_SQRT2) + 1);

    ${n.setByOffset("global_idx","valueLeft * geluRight")}
  }`}},q_=e=>{A2(e.inputs),e.compute(C2(e.inputs))}}),O2,R2,pr,j_,H_,K_,X_,Y_,Z_,Q_,J_,ew,tw,t6=M(()=>{"use strict";le(),he(),pe(),O2=(e,t,r,i,n,a,s,o,u,d,h,p)=>{let f,g;typeof o=="string"?f=g=(w,k)=>`${o}((${w}),(${k}))`:typeof o=="function"?f=g=o:(f=o.scalar,g=o.vector);let y=X("outputData",h,i.length,4),b=N("aData",u,t.length,4),E=N("bData",d,r.length,4),v;if(n)if(a){let w=z.size(t)===1,k=z.size(r)===1,T=t.length>0&&t[t.length-1]%4===0,I=r.length>0&&r[r.length-1]%4===0;w||k?v=y.setByOffset("global_idx",g(w?`${b.type.value}(${b.getByOffset("0")}.x)`:b.getByOffset("global_idx"),k?`${E.type.value}(${E.getByOffset("0")}.x)`:E.getByOffset("global_idx"))):v=`
            let outputIndices = ${y.offsetToIndices("global_idx * 4u")};
            let offsetA = ${b.broadcastedIndicesToOffset("outputIndices",y)};
            let offsetB = ${E.broadcastedIndicesToOffset("outputIndices",y)};
            ${y.setByOffset("global_idx",g(s||T?b.getByOffset("offsetA / 4u"):`${b.type.value}(${b.getByOffset("offsetA / 4u")}[offsetA % 4u])`,s||I?E.getByOffset("offsetB / 4u"):`${E.type.value}(${E.getByOffset("offsetB / 4u")}[offsetB % 4u])`))}
          `}else v=y.setByOffset("global_idx",g(b.getByOffset("global_idx"),E.getByOffset("global_idx")));else{if(!a)throw new Error("no necessary to use scalar implementation for element-wise binary op implementation.");let w=(k,T,I="")=>{let A=`aData[indexA${T}][componentA${T}]`,O=`bData[indexB${T}][componentB${T}]`;return`
            let outputIndices${T} = ${y.offsetToIndices(`global_idx * 4u + ${T}u`)};
            let offsetA${T} = ${b.broadcastedIndicesToOffset(`outputIndices${T}`,y)};
            let offsetB${T} = ${E.broadcastedIndicesToOffset(`outputIndices${T}`,y)};
            let indexA${T} = offsetA${T} / 4u;
            let indexB${T} = offsetB${T} / 4u;
            let componentA${T} = offsetA${T} % 4u;
            let componentB${T} = offsetB${T} % 4u;
            ${k}[${T}] = ${I}(${f(A,O)});
          `};h===9?v=`
            var data = vec4<u32>(0);
            ${w("data",0,"u32")}
            ${w("data",1,"u32")}
            ${w("data",2,"u32")}
            ${w("data",3,"u32")}
            outputData[global_idx] = dot(vec4<u32>(0x1, 0x100, 0x10000, 0x1000000), vec4<u32>(data));`:v=`
            ${w("outputData[global_idx]",0)}
            ${w("outputData[global_idx]",1)}
            ${w("outputData[global_idx]",2)}
            ${w("outputData[global_idx]",3)}
          `}return`
        ${e.registerUniform("vec_size","u32").declareVariables(b,E,y)}

        ${p??""}

        ${e.mainStart()}
        ${e.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.vec_size")}
        ${v}
      }`},R2=(e,t,r,i,n,a,s=r.dataType)=>{let o=r.dims.map(Number),u=i.dims.map(Number),d=!z.areEqual(o,u),h=o,p=z.size(o),f=!1,g=!1,y=[d];if(d){let b=Dn.calcShape(o,u,!1);if(!b)throw new Error("Can't perform binary op on the given tensors");h=b.slice(),p=z.size(h);let E=z.size(o)===1,v=z.size(u)===1,w=o.length>0&&o[o.length-1]%4===0,k=u.length>0&&u[u.length-1]%4===0;y.push(E),y.push(v),y.push(w),y.push(k);let T=1;for(let I=1;I<h.length;I++){let A=o[o.length-I],O=u[u.length-I];if(A===O)T*=A;else break}T%4===0?(g=!0,f=!0):(E||v||w||k)&&(f=!0)}else f=!0;return y.push(f),{name:e,shaderCache:{hint:t+y.map(b=>b.toString()).join("_"),inputDependencies:["rank","rank"]},getShaderSource:b=>O2(b,o,u,h,f,d,g,n,r.dataType,i.dataType,s,a),getRunData:()=>({outputs:[{dims:h,dataType:s}],dispatchGroup:{x:Math.ceil(p/64/4)},programUniforms:[{type:12,data:Math.ceil(z.size(h)/4)},...ee(o,u,h)]})}},pr=(e,t,r,i,n,a)=>{e.compute(R2(t,n??"",e.inputs[0],e.inputs[1],r,i,a))},j_=e=>{pr(e,"Add",(t,r)=>`${t}+${r}`)},H_=e=>{pr(e,"Div",(t,r)=>`${t}/${r}`)},K_=e=>{pr(e,"Equal",{scalar:(t,r)=>`u32(${t}==${r})`,vector:(t,r)=>`vec4<u32>(${t}==${r})`},void 0,void 0,9)},X_=e=>{pr(e,"Mul",(t,r)=>`${t}*${r}`)},Y_=e=>{let t=N("input",e.inputs[0].dataType,e.inputs[0].dims).type.value;pr(e,"Pow",{scalar:(r,i)=>`pow_custom(${r},${i})`,vector:(r,i)=>`pow_vector_custom(${r},${i})`},`
    fn pow_custom(a : ${t}, b : ${t}) -> ${t} {
      if (b == ${t}(0.0)) {
        return ${t}(1.0);
      } else if (a < ${t}(0.0) && f32(b) != floor(f32(b))) {
        return ${t}(pow(f32(a), f32(b))); // NaN
      }
      return select(sign(a), ${t}(1.0), round(f32(abs(b) % ${t}(2.0))) != 1.0) * ${t}(${t==="i32"?"round":""}(pow(f32(abs(a)), f32(b))));
    }
    fn pow_vector_custom(a : vec4<${t}>, b : vec4<${t}>) -> vec4<${t}> {
      // TODO: implement vectorized pow
      return vec4<${t}>(pow_custom(a.x, b.x), pow_custom(a.y, b.y), pow_custom(a.z, b.z), pow_custom(a.w, b.w));
    }
      `)},Z_=e=>{pr(e,"Sub",(t,r)=>`${t}-${r}`)},Q_=e=>{pr(e,"Greater",{scalar:(t,r)=>`u32(${t}>${r})`,vector:(t,r)=>`vec4<u32>(${t}>${r})`},void 0,void 0,9)},J_=e=>{pr(e,"Less",{scalar:(t,r)=>`u32(${t}<${r})`,vector:(t,r)=>`vec4<u32>(${t}<${r})`},void 0,void 0,9)},ew=e=>{pr(e,"GreaterOrEqual",{scalar:(t,r)=>`u32(${t}>=${r})`,vector:(t,r)=>`vec4<u32>(${t}>=${r})`},void 0,void 0,9)},tw=e=>{pr(e,"LessOrEqual",{scalar:(t,r)=>`u32(${t}<=${r})`,vector:(t,r)=>`vec4<u32>(${t}<=${r})`},void 0,void 0,9)}}),z2,B2,rw,iw,r6=M(()=>{"use strict";le(),he(),Xe(),pe(),z2=(e,t)=>{if(!e||e.length<1)throw new Error("too few inputs");let r=0,i=e[r],n=i.dataType,a=i.dims.length;e.forEach((s,o)=>{if(o!==r){if(s.dataType!==n)throw new Error("input tensors should be one type");if(s.dims.length!==a)throw new Error("input tensors should have the same shape");s.dims.forEach((u,d)=>{if(d!==t&&u!==i.dims[d])throw new Error("non concat dimensions must match")})}})},B2=(e,t,r,i,n=0)=>{let a=e.reduce((v,w)=>v+z.size(w.dims),0),s=new Array(e.length),o=new Array(e.length),u=new Array(e.length),d=0,h=n,p=[],f=[],g=[{type:12,data:a}];for(let v=0;v<e.length;++v)s[v]=d,o[v]=h,d+=z.size(e[v].dims),h+=e[v].dims[t],f.push(e[v].dims.length),u[v]=N(`input${v}`,i,f[v]),p.push("rank"),g.push({type:12,data:s[v]}),g.push({type:12,data:o[v]});for(let v=0;v<e.length;++v)g.push(...ee(e[v].dims));g.push(...ee(r));let y=X("output",i,r.length),b=u.map((v,w)=>{let k=`
        let inputOffset = ${`global_idx - uniforms.inputOffset${w}`};
        var outputIndices = ${v.offsetToIndices("inputOffset")};
        ${y.indicesGet("outputIndices",t)} += uniforms.outputAxisOffset${w};
        ${y.setByIndices("outputIndices",v.getByOffset("inputOffset"))}`;return e.length===1?k:w===0?`if (inputIndex == 0u) {${k}}`:w===e.length-1?`else {${k}}`:`else if (inputIndex == ${w}u) {${k}}`}).join(`
`),E=v=>`

  ${(()=>{v.registerUniform("outputSize","u32");for(let w=0;w<e.length;w++)v.registerUniform(`inputOffset${w}`,"u32"),v.registerUniform(`outputAxisOffset${w}`,"u32");return v.declareVariables(...u,y)})()}

  fn calculateInputIndex(global_idx: u32) -> u32 {
    ${u.slice(1).map((w,k)=>`if (global_idx < uniforms.inputOffset${k+1}) {
      return ${k}u;
    }`).join(`
`)}
    return ${e.length-1}u;
  }

  ${v.mainStart()}
    ${v.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}

    let inputIndex = calculateInputIndex(global_idx);
    ${b}
  }`;return{name:"Concat",shaderCache:{hint:`${t}`,inputDependencies:p},getRunData:()=>({outputs:[{dims:r,dataType:i}],dispatchGroup:{x:Math.ceil(a/64)},programUniforms:g}),getShaderSource:E}},rw=(e,t)=>{let r=e.inputs,i=r[0].dims,n=z.normalizeAxis(t.axis,i.length);z2(r,n);let a=i.slice();a[n]=r.reduce((d,h)=>d+(h.dims.length>n?h.dims[n]:0),0);let s=r.filter(d=>z.size(d.dims)>0);if(s.length===0){e.output(0,a);return}let o=e.deviceLimits.maxStorageBuffersPerShaderStage-1,u=0;for(let d=0;d<s.length;d+=o){let h=s.slice(d,d+o);e.compute(B2(h,n,a,r[0].dataType,u),{inputs:h,outputs:[0]}),u+=h.reduce((p,f)=>p+f.dims[n],0)}},iw=e=>Ce({axis:e.axis})}),Qi,Ji,en,wc,rn=M(()=>{"use strict";le(),he(),Qi=(e,t,r="f32")=>{switch(e.activation){case"Relu":return`value = max(value, ${t}(0.0));`;case"Sigmoid":return`value = (${t}(1.0) / (${t}(1.0) + exp(-value)));`;case"Clip":return`value = clamp(value, ${t}(${r}(uniforms.clip_min)), ${t}(${r}(uniforms.clip_max)));`;case"HardSigmoid":return`value = max(${t}(0.0), min(${t}(1.0), ${r}(uniforms.alpha) * value + ${r}(uniforms.beta)));`;case"LeakyRelu":return`value = select(${r}(uniforms.alpha) * value, value, value >= ${t}(0.0));`;case"Tanh":return`let e2x = exp(-2.0 * abs(value));
              value = sign(value) * (1.0 - e2x) / (1.0 + e2x);
        `;case"":return"";default:throw new Error(`Unsupported activation ${e.activation}`)}},Ji=(e,t)=>{e.activation==="Clip"?t.push({type:1,data:e.clipMax},{type:1,data:e.clipMin}):e.activation==="HardSigmoid"?t.push({type:1,data:e.alpha},{type:1,data:e.beta}):e.activation==="LeakyRelu"&&t.push({type:1,data:e.alpha})},en=(e,t)=>{e.activation==="Clip"?t.push({name:"clip_max",type:"f32"},{name:"clip_min",type:"f32"}):e.activation==="HardSigmoid"?t.push({name:"alpha",type:"f32"},{name:"beta",type:"f32"}):e.activation==="LeakyRelu"&&t.push({name:"alpha",type:"f32"})},wc=e=>{let t=e?.activation||"";if(t==="HardSigmoid"){let[r,i]=e?.activation_params||[.2,.5];return{activation:t,alpha:r,beta:i}}else if(t==="Clip"){let[r,i]=e?.activation_params||[I3,A3];return{activation:t,clipMax:i,clipMin:r}}else if(t==="LeakyRelu"){let[r]=e?.activation_params||[.01];return{activation:t,alpha:r}}return{activation:t}}}),gt,nw,vc=M(()=>{"use strict";gt=(e,t)=>{switch(e){case 1:return t;case 2:return`vec2<${t}>`;case 3:return`vec3<${t}>`;case 4:return`vec4<${t}>`;default:throw new Error(`${e}-component is not supported.`)}},nw=e=>`
      ${e?"value = value + getBiasByOutputCoords(coords);":""}
      `}),aw,i6=M(()=>{"use strict";aw=e=>`
fn getIndexFromCoords4D(coords : vec4<i32>, shape : vec4<i32>) -> i32 {
  return dot(coords, vec4<i32>(
      shape.y * shape.z * shape.w, shape.z * shape.w, shape.w, 1));
}
fn getOutputIndexFromCoords(coords : vec4<i32>) -> i32 {
  return dot(coords, vec4<i32>(
    i32(${e}.x), i32(${e}.y), i32(${e}.z), 1));
}
`}),Ra,bc,$c=M(()=>{"use strict";le(),he(),pe(),rn(),Ra=(e,t,r,i,n)=>{let a=i-r;return`
      ${Array.from({length:r}).map((s,o)=>`
      if (${Z(t.shape,o,t.rank)} != 1) {
        ${t.indicesSet(e,o,Z(n,o+a,i))}
      } else {
        ${t.indicesSet(e,o,0)}
      }`).join("")}
`},bc=(e,t,r,i,n=!1,a)=>{let s=e[0].dims,o=e[1].dims,u=s[s.length-2],d=o[o.length-1],h=s[s.length-1],p=Ke(d),f=Ke(h),g=Ke(u),y=z.size(r)/p/g,b=e.length>2,E=i?i.slice(0,-2):r.slice(0,-2),v=[z.size(E),u,d],w=[{type:12,data:y},{type:12,data:u},{type:12,data:d},{type:12,data:h}];Ji(t,w),w.push(...ee(E,s,o)),b&&w.push(...ee(e[2].dims)),w.push(...ee(v));let k=T=>{let I=mc("batch_dims",e[0].dataType,E.length),A=N("a",e[0].dataType,s.length,f),O=N("b",e[1].dataType,o.length,p),x=X("output",e[0].dataType,v.length,p),D=ft(x.type.tensor),V=Qi(t,x.type.value,D),te=[A,O],Y="";if(b){let R=n?p:1;te.push(N("bias",e[2].dataType,e[2].dims.length,R)),Y=`${n?`value += bias[col / ${R}];`:`value += ${x.type.value}(bias[row + i]);`}`}let ie=[{name:"output_size",type:"u32"},{name:"M",type:"u32"},{name:"N",type:"u32"},{name:"K",type:"u32"}];en(t,ie);let ne=()=>{let R=`var a_data: ${A.type.value};`;for(let F=0;F<f;F++)R+=`
              let b_data${F} = b[(b_offset + (k + ${F}) * uniforms.N + col) / ${p}];`;for(let F=0;F<g;F++){R+=`a_data = a[(a_offset + (row + ${F}) * uniforms.K + k) / ${f}];`;for(let P=0;P<f;P++)R+=`
            values[${F}] = fma(${O.type.value}(a_data${f===1?"":`[${P}]`}), b_data${P}, values[${F}]);
`}return R};return`
  ${T.registerUniforms(ie).registerInternalVariables(I).declareVariables(...te,x)}
  ${T.mainStart()}
    ${T.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
    let col = (global_idx % (uniforms.N / ${p})) * ${p};
    var index1 = global_idx / (uniforms.N / ${p});
    let stride1 = uniforms.M / ${g};
    let row = (index1 % stride1) * ${g};
    let batch = index1 / stride1;

    ${r.length===2?"":`let batch_indices = ${I.offsetToIndices("batch")};`}

    var a_indices: ${A.type.indices};
    ${Ra("a_indices",A,A.rank-2,I.rank,"batch_indices")}
    ${A.indicesSet("a_indices",A.rank-2,0)}
    ${A.indicesSet("a_indices",A.rank-1,0)}
    let a_offset = ${A.indicesToOffset("a_indices")};

    var b_indices: ${O.type.indices};
    ${Ra("b_indices",O,O.rank-2,I.rank,"batch_indices")}
    ${O.indicesSet("b_indices",O.rank-2,0)}
    ${O.indicesSet("b_indices",O.rank-1,0)}
    let b_offset = ${O.indicesToOffset("b_indices")};
    var values: array<${x.type.value}, ${g}>;
    for (var k: u32 = 0u; k < uniforms.K; k = k + ${f}) {
      ${ne()}
    }
    for (var i = 0u; i < ${g}u; i++) {
      var value = values[i];
      ${Y}
      ${V}
      let cur_indices = ${x.type.indices}(batch, row + i, col);
      let offset = ${x.indicesToOffset("cur_indices")};
      ${x.setByOffset(`offset / ${p}`,"value")};
    }
  }
  `};return{name:"MatMulNaive",shaderCache:{hint:`${t.activation};${p};${f};${g};${n}`,inputDependencies:b?["rank","rank","rank"]:["rank","rank"]},getRunData:()=>({outputs:[{dims:a?a(r):r,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(y/64)},programUniforms:w}),getShaderSource:k}}}),N2,M2,Hd,sd,D2,Kd,L2,_o,xc=M(()=>{"use strict";le(),he(),pe(),rn(),$c(),vc(),N2=(e,t)=>e?`
        mm_Asub[inputRow][inputCol] = mm_readA(batch,
          kStart + inputRow,
          globalRowStart / innerElementSize + inputCol${t?", batchIndices":""});
        `:`
        mm_Asub[inputRow][inputCol] = mm_readA(batch,
          globalRow + innerRow,
          kStart / innerElementSize + inputCol${t?", batchIndices":""});
        `,M2=(e,t)=>e?`
        let ACached0 = mm_Asub[k * innerElementSize][localRow];
        let ACached1 = mm_Asub[k * innerElementSize + 1][localRow];
        let ACached2 = mm_Asub[k * innerElementSize + 2][localRow];
        ${t===3?"":"let ACached3 = mm_Asub[k * innerElementSize + 3][localRow];"}
        for (var i = 0; i < rowPerThread; i = i + 1) {
          acc[i] = BCached0 * ACached0[i] + acc[i];
          acc[i] = BCached1 * ACached1[i] + acc[i];
          acc[i] = BCached2 * ACached2[i] + acc[i];
          ${t===3?"":"acc[i] = BCached3 * ACached3[i] + acc[i];"}
        }`:`
        for (var i = 0; i < rowPerThread; i = i + 1) {
          let ACached = mm_Asub[tileRow + i][k];
          acc[i] = BCached0 * ACached.x + acc[i];
          acc[i] = BCached1 * ACached.y + acc[i];
          acc[i] = BCached2 * ACached.z + acc[i];
          ${t===3?"":"acc[i] = BCached3 * ACached.w + acc[i];"}
        }`,Hd=(e,t,r="f32",i,n=!1,a=32,s=!1,o=32)=>{let u=t[1]*e[1],d=t[0]*e[0],h=n?u:a,p=n?a:u,f=h/t[0],g=a/t[1];if(!((n&&f===4&&e[1]===4||!n&&(f===3||f===4))&&h%t[0]===0&&a%t[1]===0&&e[0]===4))throw new Error(`If transposeA ${n} is true, innerElementSize ${f} and workPerThread[1] ${e[1]} must be 4.
      Otherwise, innerElementSize ${f} must be 3 or 4.
  tileAWidth ${h} must be divisible by workgroupSize[0]${t[0]}. tileInner ${a} must be divisible by workgroupSize[1] ${t[1]}. colPerThread ${e[0]} must be 4.`);return`
var<workgroup> mm_Asub: array<array<vec${f}<${r}>, ${h/f}>, ${p}>;
var<workgroup> mm_Bsub: array<array<vec4<${r}>, ${d/e[0]}>, ${a}>;

const rowPerThread = ${e[1]};
const colPerThread = ${e[0]};
const innerElementSize = ${f};
const tileInner = ${a};

@compute @workgroup_size(${t[0]}, ${t[1]}, ${t[2]})
fn main(@builtin(local_invocation_id) localId : vec3<u32>,
        @builtin(global_invocation_id) globalId : vec3<u32>,
        @builtin(workgroup_id) workgroupId : vec3<u32>) {
  let localRow = i32(localId.y);
  let tileRow = localRow * rowPerThread;
  let tileCol = i32(localId.x);

  let globalRow =i32(globalId.y) * rowPerThread;
  let globalCol = i32(globalId.x);
  let batch = ${s?"0":"i32(globalId.z)"};
  ${i?`let batchIndices = ${i.offsetToIndices("u32(batch)")};`:""}
  let globalRowStart = i32(workgroupId.y) * ${u};

  let num_tiles = ${s?`${Math.ceil(o/a)}`:"(uniforms.dim_inner - 1) / tileInner + 1"};
  var kStart = ${s?`i32(globalId.z) * ${o}`:"0"};

  var acc: array<vec4<${r}>, rowPerThread>;

  // Loop over shared dimension.
  let tileRowB = localRow * ${g};
  for (var t = 0; t < num_tiles; t = t + 1) {
      // Load one tile of A into local memory.
      for (var innerRow = 0; innerRow < rowPerThread; innerRow = innerRow + 1) {
          let inputRow = tileRow + innerRow;
          let inputCol = tileCol;
          ${N2(n,i)}
      }

      // Load one tile of B into local memory.
      for (var innerRow = 0; innerRow < ${g}; innerRow = innerRow + 1) {
          let inputRow = tileRowB + innerRow;
          let inputCol = tileCol;
          mm_Bsub[inputRow][inputCol] = mm_readB(batch, kStart + inputRow, globalCol${i?", batchIndices":""});
      }
      kStart = kStart + tileInner;
      workgroupBarrier();

      // Compute acc values for a single thread.
      for (var k = 0; k < tileInner / innerElementSize; k = k + 1) {
          let BCached0 = mm_Bsub[k * innerElementSize][tileCol];
          let BCached1 = mm_Bsub[k * innerElementSize + 1][tileCol];
          let BCached2 = mm_Bsub[k * innerElementSize + 2][tileCol];
          ${f===3?"":"let BCached3 = mm_Bsub[k * innerElementSize + 3][tileCol];"}

          ${M2(n,f)}
      }

      workgroupBarrier();
  }

  for (var innerRow = 0; innerRow < rowPerThread; innerRow = innerRow + 1) {
      mm_write(batch, globalRow + innerRow, globalCol, acc[innerRow]);
  }
}`},sd=(e,t)=>e?`
            mm_Asub[inputRow][inputCol] = mm_readA(batch,
              kStart + inputRow,
              globalRowStart + inputCol${t?", batchIndices":""});
            `:`
            mm_Asub[inputRow][inputCol] = mm_readA(batch,
              globalRowStart + inputRow,
              kStart + inputCol${t?", batchIndices":""});
            `,D2=e=>e?"let ACached = mm_Asub[k][tileRow + innerRow];":"let ACached = mm_Asub[tileRow + innerRow][k];",Kd=(e,t,r="f32",i,n=!1,a=32,s=!1,o=32,u=!1)=>{let d=e[1]*t[1],h=e[0]*t[0],p=n?d:a,f=n?a:d;if(!(f%t[1]===0&&p%t[0]===0&&a%t[1]===0))throw new Error(`tileAHight ${f} must be divisible by workgroupSize[1]${t[1]}, tileAWidth ${p} must be divisible by workgroupSize[0]${t[0]}, tileInner ${a} must be divisible by workgroupSize[1]${t[1]}`);let g=f/t[1],y=p/t[0],b=a/t[1],E=u?`
    let localRow = i32(localId.y);
    let localCol = i32(localId.x);
    let globalRowStart = i32(workgroupId.y) * ${d};
    let globalColStart = i32(workgroupId.x) * ${h};

    // Loop over shared dimension.
    for (var t = 0; t < num_tiles; t = t + 1) {
      // Load one tile of A into local memory.
      for (var inputRow = localRow; inputRow < ${f}; inputRow = inputRow + ${t[1]}) {
        for (var inputCol = localCol; inputCol < ${p}; inputCol = inputCol + ${t[0]}) {
          ${sd(n,i)}
        }
      }
      // Load one tile of B into local memory.
      for (var inputRow = localRow; inputRow < ${a}; inputRow = inputRow + ${t[1]}) {
            for (var inputCol = localCol; inputCol < ${h}; inputCol = inputCol + ${t[0]}) {
          mm_Bsub[inputRow][inputCol] = mm_readB(batch,
            kStart + inputRow,
            globalColStart + inputCol${i?", batchIndices":""});
        }
      }
      kStart = kStart + tileInner;
      workgroupBarrier();

      // Compute acc values for a single thread.
      var BCached : array<${r}, colPerThread>;
      for (var k = 0; k < tileInner; k = k + 1) {
        for (var inner = 0; inner < colPerThread; inner = inner + 1) {
          BCached[inner] = mm_Bsub[k][localCol + inner * ${t[0]}];
        }
        for (var innerRow = 0; innerRow < rowPerThread; innerRow = innerRow + 1) {
          let ACached = ${n?`mm_Asub[k][localRow + innerRow * ${t[1]}];`:`mm_Asub[localRow + innerRow * ${t[1]}][k];`}
          for (var innerCol = 0; innerCol < colPerThread; innerCol = innerCol + 1) {
            acc[innerRow][innerCol] = acc[innerRow][innerCol] +
                ACached * BCached[innerCol];
          }
        }
      }
      workgroupBarrier();
    }
    for (var innerRow = 0; innerRow < rowPerThread; innerRow = innerRow + 1) {
      let gRow = globalRowStart + localRow + innerRow * ${t[1]};
      for (var innerCol = 0; innerCol < colPerThread; innerCol = innerCol + 1) {
        let gCol = globalColStart + localCol + innerCol * ${t[0]};
        mm_write(batch, gRow, gCol, acc[innerRow][innerCol]);
      }
    }
    `:`
let tileRow = i32(localId.y) * rowPerThread;
let tileCol = i32(localId.x) * colPerThread;

let globalRow = i32(globalId.y) * rowPerThread;
let globalCol = i32(globalId.x) * colPerThread;
let globalRowStart = i32(workgroupId.y) * ${d};

let tileRowA = i32(localId.y) * ${g};
let tileColA = i32(localId.x) * ${y};
let tileRowB = i32(localId.y) * ${b};
// Loop over shared dimension.
for (var t = 0; t < num_tiles; t = t + 1) {
  // Load one tile of A into local memory.
  for (var innerRow = 0; innerRow < ${g}; innerRow = innerRow + 1) {
    for (var innerCol = 0; innerCol < ${y}; innerCol = innerCol + 1) {
      let inputRow = tileRowA + innerRow;
      let inputCol = tileColA + innerCol;
      ${sd(n,i)}
    }
  }

  // Load one tile of B into local memory.
  for (var innerRow = 0; innerRow < ${b}; innerRow = innerRow + 1) {
    for (var innerCol = 0; innerCol < colPerThread; innerCol = innerCol + 1) {
      let inputRow = tileRowB + innerRow;
      let inputCol = tileCol + innerCol;
      mm_Bsub[inputRow][inputCol] = mm_readB(batch,
        kStart + inputRow,
        globalCol + innerCol${i?", batchIndices":""});
    }
  }
  kStart = kStart + tileInner;
  workgroupBarrier();

  // Compute acc values for a single thread.
  var BCached : array<${r}, colPerThread>;
  for (var k = 0; k < tileInner; k = k + 1) {
    for (var inner = 0; inner < colPerThread; inner = inner + 1) {
      BCached[inner] = mm_Bsub[k][tileCol + inner];
    }

    for (var innerRow = 0; innerRow < rowPerThread; innerRow = innerRow + 1) {
      ${D2(n)}
      for (var innerCol = 0; innerCol < colPerThread; innerCol = innerCol + 1) {
        acc[innerRow][innerCol] = acc[innerRow][innerCol] + ACached * BCached[innerCol];
      }
    }
  }

  workgroupBarrier();
}

for (var innerRow = 0; innerRow < rowPerThread; innerRow = innerRow + 1) {
  for (var innerCol = 0; innerCol < colPerThread; innerCol = innerCol + 1) {
    mm_write(batch, globalRow + innerRow, globalCol + innerCol,
        acc[innerRow][innerCol]);
  }
}
`;return`
  var<workgroup> mm_Asub : array<array<${r}, ${p}>, ${f}>;
  var<workgroup> mm_Bsub : array<array<${r}, ${h}>, ${a}>;
  const rowPerThread = ${e[1]};
  const colPerThread = ${e[0]};
  const tileInner = ${a};

@compute @workgroup_size(${t[0]}, ${t[1]}, ${t[2]})
fn main(@builtin(local_invocation_id) localId : vec3<u32>,
        @builtin(global_invocation_id) globalId : vec3<u32>,
        @builtin(workgroup_id) workgroupId : vec3<u32>) {
    let batch = ${s?"0":"i32(globalId.z)"};
    ${i?`let batchIndices = ${i.offsetToIndices("u32(batch)")};`:""}
    let num_tiles = ${s?`${Math.ceil(o/a)}`:"(uniforms.dim_inner - 1) / tileInner + 1"};
    var kStart = ${s?`i32(globalId.z) * ${o}`:"0"};

    var acc : array<array<${r}, colPerThread>, rowPerThread>;
    ${E}
  }
`},L2=(e,t,r,i,n=!1)=>{let[a,s,o,u]=i,d=ft(i[0].type.tensor);return`
    fn mm_readA(batch: i32, row: i32, colIn: i32, batchIndices: ${a.type.indices}) -> ${gt(e,d)} {
      var value = ${gt(e,d)}(0.0);
      let col = colIn * ${e};
      if(row < uniforms.dim_a_outer && col < uniforms.dim_inner)
      {
        var aIndices: ${s.type.indices};
        ${Ra("aIndices",s,s.rank-2,a.rank,"batchIndices")}
        ${s.indicesSet("aIndices",s.rank-2,"u32(row)")}
        ${s.indicesSet("aIndices",s.rank-1,"u32(colIn)")}
        value = ${s.getByIndices("aIndices")};
      }
      return value;
    }

    fn mm_readB(batch: i32, row: i32, colIn: i32, batchIndices: ${a.type.indices}) -> ${gt(e,d)} {
      var value = ${gt(e,d)}(0.0);
      let col = colIn * ${e};
      if(row < uniforms.dim_inner && col < uniforms.dim_b_outer)
      {
        var bIndices: ${o.type.indices};
        ${Ra("bIndices",o,o.rank-2,a.rank,"batchIndices")}
        ${o.indicesSet("bIndices",o.rank-2,"u32(row)")}
        ${o.indicesSet("bIndices",o.rank-1,"u32(colIn)")}
        value = ${o.getByIndices("bIndices")};
      }
      return value;
    }

    fn mm_write(batch: i32, row: i32, colIn: i32, valueIn: ${gt(e,d)}) {
      let col = colIn * ${e};
      if (row < uniforms.dim_a_outer && col < uniforms.dim_b_outer) {
        var value = valueIn;
        let coords = vec3<i32>(batch, row, colIn);
        ${t?`value = value + ${n?"bias[colIn]":`${gt(e,d)}(bias[row])`};`:""}
        ${r}
        ${u.setByIndices("vec3<u32>(coords)","value")}
      }
    }
    `},_o=(e,t,r,i,n=!1,a)=>{let s=e[0].dims,o=e[1].dims,u=s.slice(0,-2),d=o.slice(0,-2),h=i?i.slice(0,-2):r.slice(0,-2),p=z.size(h),f=s[s.length-2],g=s[s.length-1],y=o[o.length-1],b=g%4===0&&y%4===0,E=f<=8?[4,1,1]:[4,4,1],v=[8,8,1],w=[Math.ceil(y/v[0]/E[0]),Math.ceil(f/v[1]/E[1]),Math.ceil(p/v[2]/E[2])],k=b?4:1,T=[...u,f,g/k],I=T.length,A=[...d,g,y/k],O=A.length,x=[p,f,y/k],D=[{type:6,data:f},{type:6,data:y},{type:6,data:g}];Ji(t,D),D.push(...ee(h,T,A));let V=["rank","rank"],te=e.length>2;te&&(D.push(...ee(e[2].dims)),V.push("rank")),D.push(...ee(x));let Y=ie=>{let ne=h.length,R=mc("batchDims",e[0].dataType,ne,1),F=ft(e[0].dataType),P=N("a",e[0].dataType,I,k),we=N("b",e[1].dataType,O,k),oe=X("result",e[0].dataType,x.length,k),ce=[P,we];if(te){let Pe=n?k:1;ce.push(N("bias",e[2].dataType,e[2].dims.length,Pe))}let L=[{name:"dim_a_outer",type:"i32"},{name:"dim_b_outer",type:"i32"},{name:"dim_inner",type:"i32"}];en(t,L);let H=ft(oe.type.tensor),j=Qi(t,oe.type.value,H),K=L2(k,te,j,[R,P,we,oe],n);return`
  ${ie.registerUniforms(L).registerInternalVariables(R).declareVariables(...ce,oe)}
  ${K}
  ${b?Hd(E,v,F,R):Kd(E,v,F,R)}
                   `};return{name:"MatMul",shaderCache:{hint:`${E};${t.activation};${b};${n}`,inputDependencies:V},getRunData:()=>({outputs:[{dims:a?a(r):r,dataType:e[0].dataType}],dispatchGroup:{x:w[0],y:w[1],z:w[2]},programUniforms:D}),getShaderSource:Y}}}),P2,sw,n6=M(()=>{"use strict";le(),Qr(),pe(),rn(),vc(),i6(),xc(),P2=(e,t,r,i,n=!1,a,s=4,o=4,u=4,d="f32")=>{let h=D=>{switch(D){case 1:return"resData = x[xIndex];";case 3:return`resData = vec3<${d}>(x[xIndex], x[xIndex + 1], x[xIndex + 2]);`;case 4:return"resData = x[xIndex / 4];";default:throw new Error(`innerElementSize ${D} is not supported.`)}},p=D=>{switch(D){case 1:return"return w[row * i32(uniforms.w_shape[3]) + colIn];";case 4:return"return w[row * i32(uniforms.w_shape[3]) / 4 + colIn];";default:throw new Error(`innerElementSize ${D} is not supported.`)}},f=e?`
    let coord = vec4<i32>(batch, xRow, xCol, xCh);
    `:`
    let coord = vec4<i32>(batch, xCh, xRow, xCol);
    `,g=e?`
    let coords = vec4<i32>(
      batch,
      row / outWidth,
      row % outWidth,
      col);
    `:`
    let coords = vec4<i32>(
      batch,
      row,
      col / outWidth,
      col % outWidth);
    `,y=e?"i32(uniforms.x_shape[1])":"i32(uniforms.x_shape[2])",b=e?"i32(uniforms.x_shape[2])":"i32(uniforms.x_shape[3])",E=e?"row":"col",v=e?"col":"row",w=`
    let inChannels = i32(uniforms.w_shape[2]);
    let outWidth = ${e?"i32(uniforms.result_shape[2])":"i32(uniforms.result_shape[3])"};
    let outRow = ${E} / outWidth;
    let outCol = ${E} % outWidth;

    let WRow = ${v} / (i32(uniforms.w_shape[1]) * inChannels);
    let WCol = ${v} / inChannels % i32(uniforms.w_shape[1]);
    let xRow = outRow * uniforms.stride[0] + uniforms.dilation[0] * WRow - uniforms.pad[0];
    let xCol = outCol * uniforms.stride[1] + uniforms.dilation[1] * WCol - uniforms.pad[1];
    let xCh = ${v} % inChannels;
    var resData = ${gt(s,d)}(0.0);
    // The bounds checking is always needed since we use it to pad zero for
    // the 'same' padding type.
    if (xRow >= 0 && xRow < ${y} && xCol >= 0 && xCol < ${b}) {
      ${f}
      let xIndex = getIndexFromCoords4D(coord, vec4<i32>(uniforms.x_shape));
      ${h(s)}
    }
    return resData;`,k=e?t&&i?`
    let col = colIn * ${s};
    ${w}`:`
    let col = colIn * ${s};
    if (row < uniforms.dim_a_outer && col < uniforms.dim_inner) {
      ${w}
    }
    return ${gt(s,d)}(0.0);`:i&&r?`
    let col = colIn * ${s};
    ${w}`:`
    let col = colIn * ${s};
    if (row < uniforms.dim_inner && col < uniforms.dim_b_outer) {
      ${w}
    }
    return ${gt(s,d)}(0.0);`,T=e?i&&r?p(o):`
    let col = colIn * ${o};
    if (row < uniforms.dim_inner && col < uniforms.dim_b_outer) {
      ${p(o)}
    }
    return ${gt(o,d)}(0.0);`:`
    let col = colIn * ${o};
    if (row < uniforms.dim_inner && col < uniforms.dim_a_outer) {
      ${p(o)}
    }
    return ${gt(o,d)}(0.0);`,I=gt(u,d),A=gt(e?s:o,d),O=gt(e?o:s,d),x=Qi(a,I,d);return`
    fn mm_readA(batch: i32, row : i32, colIn : i32) -> ${A} {
      ${e?k:T}
    }

    fn mm_readB(batch: i32, row : i32, colIn : i32) -> ${O} {
      ${e?T:k}
    }

    fn mm_write(batch: i32, row : i32, colIn : i32, valueIn : ${I}) {
      let col = colIn * ${u};
      if (row < uniforms.dim_a_outer && col < uniforms.dim_b_outer)
      {
      var value = valueIn;
      let outWidth = ${e?"i32(uniforms.result_shape[2])":"i32(uniforms.result_shape[3])"};
      ${g}
      ${nw(n)}
      ${x}
      setOutputAtCoords(coords[0], coords[1], coords[2], coords[3], value);
      }
    }`},sw=(e,t,r,i,n,a,s,o,u)=>{let d=t.format==="NHWC",h=d?e[0].dims[3]:e[0].dims[1],p=r[0],f=d?r[2]:r[3],g=d?r[1]:r[2],y=d?r[3]:r[1],b=d&&(h%4===0||h%3===0)&&y%4===0,E=d?y:f*g,v=d?f*g:y,w=[8,8,1],k=i<=8?[4,1,1]:[4,4,1],T=[Math.ceil(E/w[0]/k[0]),Math.ceil(v/w[1]/k[1]),Math.ceil(p/w[2]/k[2])];xe("verbose",()=>`[conv2d_mm_webgpu] dispatch = ${T}`);let I=b?d&&h%4!==0?3:4:1,A=w[1]*k[1],O=w[0]*k[0],x=Math.max(w[0]*I,w[1]),D=i%A===0,V=n%O===0,te=a%x===0,Y=b?[I,4,4]:[1,1,1],ie=[{type:6,data:i},{type:6,data:n},{type:6,data:a},{type:6,data:[t.pads[0],t.pads[1]]},{type:6,data:t.strides},{type:6,data:t.dilations}];Ji(t,ie),ie.push(...ee(e[0].dims,e[1].dims));let ne=["rank","rank"];s&&(ie.push(...ee(e[2].dims)),ne.push("rank")),ie.push(...ee(r));let R=F=>{let P=[{name:"dim_a_outer",type:"i32"},{name:"dim_b_outer",type:"i32"},{name:"dim_inner",type:"i32"},{name:"pad",type:"i32",length:2},{name:"stride",type:"i32",length:2},{name:"dilation",type:"i32",length:2}];en(t,P);let we=b?4:1,oe=ft(e[0].dataType),ce=`
      fn setOutputAtIndex(flatIndex : i32, value : ${b?`vec4<${oe}>`:oe}) {
        result[flatIndex] = ${b?`vec4<${oe}>`:oe}(value);
      }
      fn setOutputAtCoords(d0 : i32, d1 : i32, d2 : i32, d3 : i32, value : ${b?`vec4<${oe}>`:oe}) {
        let flatIndex = getOutputIndexFromCoords(vec4<i32>(d0, d1, d2, d3));
        setOutputAtIndex(flatIndex ${b?"/ 4":""}, value);
      }`,L=N("x",e[0].dataType,e[0].dims.length,I===3?1:I),H=N("w",e[1].dataType,e[1].dims.length,we),j=[L,H],K=X("result",e[0].dataType,r.length,we);if(s){let Pe=N("bias",e[2].dataType,e[2].dims.length,we);j.push(Pe),ce+=`
        fn getBiasByOutputCoords(coords : vec4<i32>) -> ${b?`vec4<${oe}>`:oe} {
          return bias[coords.${d?"w":"y"}${b?"/ 4":""}];
        }`}return`
        ${aw("uniforms.result_strides")}
        //struct Uniforms { xShape : vec4<i32>, wShape : vec4<i32>, outShape : vec4<i32>,
        //  outShapeStrides: vec3<i32>, filterDims : vec2<i32>, pad : vec2<i32>, stride : vec2<i32>,
        //  dilation : vec2<i32>, dimAOuter : i32, dimBOuter : i32, dimInner : i32 };
        ${F.registerUniforms(P).declareVariables(...j,K)}
        ${ce}
        ${P2(d,D,V,te,s,t,Y[0],Y[1],Y[2],oe)}
        ${b?Hd(k,w,oe,void 0,!d,x):Kd(k,w,oe,void 0,!d,x,!1,void 0,o)}`};return{name:"Conv2DMatMul",shaderCache:{hint:`${t.cacheKey};${I};${b};${D};${V};${te};${A};${O};${x}`,inputDependencies:ne},getRunData:()=>({outputs:[{dims:u?u(r):r,dataType:e[0].dataType}],dispatchGroup:{x:T[0],y:T[1],z:T[2]},programUniforms:ie}),getShaderSource:R}}}),U2,od,ba,F2,ud,G2,ow,uw,a6=M(()=>{"use strict";le(),Qr(),he(),pe(),rn(),vc(),U2=e=>{let t=1;for(let r=0;r<e.length;r++)t*=e[r];return t},od=e=>typeof e=="number"?[e,e,e]:e,ba=(e,t)=>t<=1?e:e+(e-1)*(t-1),F2=(e,t,r,i=1)=>{let n=ba(t,i);return Math.floor((e[0]*(r-1)-r+n)/2)},ud=(e,t,r,i,n)=>{n==null&&(n=F2(e,t[0],i[0]));let a=[0,0,0,r];for(let s=0;s<3;s++)e[s]+2*n>=t[s]&&(a[s]=Math.trunc((e[s]-t[s]+2*n)/i[s]+1));return a},G2=(e,t,r,i,n,a,s,o,u,d)=>{let h,p,f,g;if(e==="VALID"&&(e=0),typeof e=="number"){h={top:e,bottom:e,left:e,right:e,front:e,back:e};let y=ud([t,r,i,1],[o,u,d],1,[n,a,s],e);p=y[0],f=y[1],g=y[2]}else if(Array.isArray(e)){if(!e.every((b,E,v)=>b===v[0]))throw Error(`Unsupported padding parameter: ${e}`);h={top:e[0],bottom:e[1],left:e[2],right:e[3],front:e[4],back:e[5]};let y=ud([t,r,i,1],[o,u,d],1,[n,a,s],e[0]);p=y[0],f=y[1],g=y[2]}else if(e==="SAME_UPPER"){p=Math.ceil(t/n),f=Math.ceil(r/a),g=Math.ceil(i/s);let y=(p-1)*n+o-t,b=(f-1)*a+u-r,E=(g-1)*s+d-i,v=Math.floor(y/2),w=y-v,k=Math.floor(b/2),T=b-k,I=Math.floor(E/2),A=E-I;h={top:k,bottom:T,left:I,right:A,front:v,back:w}}else throw Error(`Unknown padding parameter: ${e}`);return{padInfo:h,outDepth:p,outHeight:f,outWidth:g}},ow=(e,t,r,i,n,a=!1,s="channelsLast")=>{let o,u,d,h,p;if(s==="channelsLast")[o,u,d,h,p]=e;else if(s==="channelsFirst")[o,p,u,d,h]=e;else throw new Error(`Unknown dataFormat ${s}`);let[f,,g,y,b]=t,[E,v,w]=od(r),[k,T,I]=od(i),A=ba(g,k),O=ba(y,T),x=ba(b,I),{padInfo:D,outDepth:V,outHeight:te,outWidth:Y}=G2(n,u,d,h,E,v,w,A,O,x),ie=a?f*p:f,ne=[0,0,0,0,0];return s==="channelsFirst"?ne=[o,ie,V,te,Y]:s==="channelsLast"&&(ne=[o,V,te,Y,ie]),{batchSize:o,dataFormat:s,inDepth:u,inHeight:d,inWidth:h,inChannels:p,outDepth:V,outHeight:te,outWidth:Y,outChannels:ie,padInfo:D,strideDepth:E,strideHeight:v,strideWidth:w,filterDepth:g,filterHeight:y,filterWidth:b,effectiveFilterDepth:A,effectiveFilterHeight:O,effectiveFilterWidth:x,dilationDepth:k,dilationHeight:T,dilationWidth:I,inShape:e,outShape:ne,filterShape:t}},uw=(e,t,r,i,n,a)=>{let s=a==="channelsLast",o=s?e[0].dims[3]:e[0].dims[1],u=!1,d=[64,1,1],h={x:r.map((w,k)=>k)},p=[Math.ceil(U2(h.x.map(w=>r[w]))/d[0]),1,1];xe("verbose",()=>`[conv3d_naive_webgpu] dispatch = ${p}`);let f=u?s&&o%4!==0?3:4:1,g=z.size(r),y=[{type:12,data:g},{type:12,data:i},{type:12,data:n},{type:12,data:t.strides},{type:12,data:t.dilations}];Ji(t,y),y.push(...ee(e[0].dims,e[1].dims));let b=["rank","rank"],E=e.length===3;E&&(y.push(...ee(e[2].dims)),b.push("rank")),y.push(...ee(r));let v=w=>{let k=[{name:"output_size",type:"u32"},{name:"filter_dims",type:"u32",length:i.length},{name:"pads",type:"u32",length:n.length},{name:"strides",type:"u32",length:t.strides.length},{name:"dilations",type:"u32",length:t.dilations.length}];en(t,k);let T=u?4:1,I=ft(e[0].dataType),A=N("x",e[0].dataType,e[0].dims.length,f===3?1:f),O=N("W",e[1].dataType,e[1].dims.length,T),x=[A,O],D=X("result",e[0].dataType,r.length,T),V="";if(E){let ie=N("bias",e[2].dataType,e[2].dims.length,T);x.push(ie),V+=`
        fn getBiasByOutputCoords(coords : array<u32, 5>) -> ${u?`vec4<${I}>`:I} {
          return bias[${s?Z("coords",4,5):Z("coords",1,5)}${u?"/ 4":""}];
        }`}let te=gt(f,I),Y=Qi(t,te,I);return`
            ${V}
            fn getX(d0 : u32, d1 : u32, d2 : u32, d3 : u32, d4 : u32) -> ${I} {
              let aIndices = array<u32, 5>(d0, d1, d2, d3, d4);
              return ${A.getByIndices("aIndices")};
            }
            fn getW(d0 : u32, d1 : u32, d2 : u32, d3 : u32, d4 : u32) -> ${I} {
              let aIndices = array<u32, 5>(d0, d1, d2, d3, d4);
              return ${O.getByIndices("aIndices")};
            }
          ${w.registerUniforms(k).declareVariables(...x,D)}
          ${w.mainStart()}
          ${w.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
              let coords = ${D.offsetToIndices("global_idx")};
              let batch = ${Z("coords",0,A.rank)};
              let d2 = ${s?Z("coords",A.rank-1,A.rank):Z("coords",1,A.rank)};
              let xFRCCorner = vec3<u32>(${s?Z("coords",1,A.rank):Z("coords",2,A.rank)},
              ${s?Z("coords",2,A.rank):Z("coords",3,A.rank)},
              ${s?Z("coords",3,A.rank):Z("coords",4,A.rank)}) * uniforms.strides - uniforms.pads;
              let xFCorner = xFRCCorner.x;
              let xRCorner = xFRCCorner.y;
              let xCCorner = xFRCCorner.z;
              let xShapeY = ${s?Z("uniforms.x_shape",1,A.rank):Z("uniforms.x_shape",2,A.rank)};
              let xShapeZ = ${s?Z("uniforms.x_shape",2,A.rank):Z("uniforms.x_shape",3,A.rank)};
              let xShapeW = ${s?Z("uniforms.x_shape",3,A.rank):Z("uniforms.x_shape",4,A.rank)};
              let xShapeU = ${s?Z("uniforms.x_shape",4,A.rank):Z("uniforms.x_shape",1,A.rank)};
              let inputDepthNearestVec4 = (xShapeU / 4) * 4;
              let inputDepthVec4Remainder = xShapeU % 4;

              var value = ${I}(0);
              for (var wF = 0u; wF < uniforms.filter_dims[0]; wF++) {
                let xF = xFCorner + wF * uniforms.dilations[0];
                if (xF < 0 || xF >= xShapeY) {
                  continue;
                }

                for (var wR = 0u; wR < uniforms.filter_dims[1]; wR++) {
                  let xR = xRCorner + wR * uniforms.dilations[1];
                  if (xR < 0 || xR >= xShapeZ) {
                    continue;
                  }

                  for (var wC = 0u; wC < uniforms.filter_dims[2]; wC++) {
                    let xC = xCCorner + wC * uniforms.dilations[2];
                    if (xC < 0 || xC >= xShapeW) {
                      continue;
                    }

                    for (var d1 = 0u; d1 < inputDepthNearestVec4; d1 += 4) {
                      ${s?`let xValues = vec4<${I}>(
                               getX(batch, xF, xR, xC, d1),
                               getX(batch, xF, xR, xC, d1 + 1),
                               getX(batch, xF, xR, xC, d1 + 2),
                               getX(batch, xF, xR, xC, d1 + 3));
                            `:`let xValues = vec4<${I}>(
                               getX(batch, d1, xF, xR, xC),
                               getX(batch, d1 + 1, xF, xR, xC),
                               getX(batch, d1 + 2, xF, xR, xC),
                               getX(batch, d1 + 3, xF, xR, xC));
                            `}
                            let wValues = vec4<${I}>(
                              getW(d2, d1, wF, wR, wC),
                              getW(d2, d1 + 1, wF, wR, wC),
                              getW(d2, d1 + 2, wF, wR, wC),
                              getW(d2, d1 + 3, wF, wR, wC));
                      value += dot(xValues, wValues);
                    }
                    if (inputDepthVec4Remainder == 1) {
                        ${s?`value += getX(batch, xF, xR, xC, inputDepthNearestVec4)
                          * getW(d2, inputDepthNearestVec4, wF, wR, wC);`:`value += getX(batch, inputDepthNearestVec4, xF, xR, xC)
                          * getW(d2, inputDepthNearestVec4, wF, wR, wC);`}
                    } else if (inputDepthVec4Remainder == 2) {
                      ${s?`let xValues = vec2<${I}>(
                        getX(batch, xF, xR, xC, inputDepthNearestVec4),
                        getX(batch, xF, xR, xC, inputDepthNearestVec4 + 1));
                      `:`let xValues = vec2<${I}>(
                        getX(batch, inputDepthNearestVec4, xF, xR, xC),
                        getX(batch, inputDepthNearestVec4 + 1, xF, xR, xC));
                    `}
                    let wValues = vec2<${I}>(
                      getW(d2, inputDepthNearestVec4, wF, wR, wC),
                      getW(d2, inputDepthNearestVec4 + 1, wF, wR, wC));
                      value += dot(xValues, wValues);
                    } else if (inputDepthVec4Remainder == 3) {
                      ${s?`let xValues = vec3<${I}>(
                        getX(batch, xF, xR, xC, inputDepthNearestVec4),
                        getX(batch, xF, xR, xC, inputDepthNearestVec4 + 1),
                        getX(batch, xF, xR, xC, inputDepthNearestVec4 + 2));
                      `:`let xValues = vec3<${I}>(
                        getX(batch, inputDepthNearestVec4, xF, xR, xC),
                        getX(batch, inputDepthNearestVec4 + 1, xF, xR, xC),
                        getX(batch, inputDepthNearestVec4 + 2, xF, xR, xC));
                    `}
                    let wValues = vec3<${I}>(
                      getW(d2, inputDepthNearestVec4, wF, wR, wC),
                      getW(d2, inputDepthNearestVec4 + 1, wF, wR, wC),
                      getW(d2, inputDepthNearestVec4 + 2, wF, wR, wC));
                      value += dot(xValues, wValues);
                    }
                  }
                }
              }
              ${E?"value = value + getBiasByOutputCoords(coords)":""};
              ${Y}
              result[global_idx] = ${I}(value);
          }`};return{name:"Conv3DNaive",shaderCache:{hint:`${t.cacheKey};${s};${f};${E}`,inputDependencies:b},getRunData:()=>({outputs:[{dims:r,dataType:e[0].dataType}],dispatchGroup:{x:p[0],y:p[1],z:p[2]},programUniforms:y}),getShaderSource:v}}}),lw,dw,s6=M(()=>{"use strict";le(),he(),pe(),rn(),lw=(e,t,r,i)=>{let n=e.length>2,a=n?"value += b[output_channel];":"",s=e[0].dims,o=e[1].dims,u=t.format==="NHWC",d=u?r[3]:r[1],h=d/t.group,p=u&&h>=4?Ke(d):1,f=z.size(r)/p,g=[{type:12,data:f},{type:12,data:t.dilations},{type:12,data:[t.strides[0],t.strides[1]]},{type:12,data:[t.pads[0],t.pads[1]]},{type:12,data:h}];Ji(t,g),g.push(...ee(s,[o[0],o[1],o[2],o[3]/p]));let y=n?["rank","rank","rank"]:["rank","rank"];g.push(...ee([r[0],r[1],r[2],r[3]/p]));let b=E=>{let v=X("output",e[0].dataType,r.length,p),w=ft(v.type.tensor),k=Qi(t,v.type.value,w),T=N("x",e[0].dataType,s.length),I=N("w",e[1].dataType,o.length,p),A=[T,I];n&&A.push(N("b",e[2].dataType,e[2].dims,p));let O=[{name:"output_size",type:"u32"},{name:"dilations",type:"u32",length:t.dilations.length},{name:"strides",type:"u32",length:2},{name:"pads",type:"u32",length:2},{name:"output_channels_per_group",type:"u32"}];en(t,O);let x=u?`
      for (var wHeight: u32 = 0u; wHeight < uniforms.w_shape[0]; wHeight++) {
        let xHeight = xRCCorner.x + wHeight * uniforms.dilations[0];

        if (xHeight < 0u || xHeight >= uniforms.x_shape[1]) {
          continue;
        }

        for (var wWidth: u32 = 0u; wWidth < uniforms.w_shape[1]; wWidth++) {
          let xWidth = xRCCorner.y + wWidth * uniforms.dilations[1];
          if (xWidth < 0u || xWidth >= uniforms.x_shape[2]) {
            continue;
          }

          for (var wInChannel: u32 = 0u; wInChannel < uniforms.w_shape[2]; wInChannel++) {
            let input_channel = in_channel_offset + wInChannel;
            let xVal = ${T.get("batch","xHeight","xWidth","input_channel")};
            let wVal = ${I.get("wHeight","wWidth","wInChannel","output_channel")};
            value += xVal * wVal;
          }
        }
      }
      `:`
      for (var wInChannel: u32 = 0u; wInChannel < uniforms.w_shape[1]; wInChannel++) {
        let input_channel = in_channel_offset + wInChannel;
        for (var wHeight: u32 = 0u; wHeight < uniforms.w_shape[2]; wHeight++) {
          let xHeight = xRCCorner.x + wHeight * uniforms.dilations[0];

          if (xHeight < 0u || xHeight >= uniforms.x_shape[2]) {
            continue;
          }

          for (var wWidth: u32 = 0u; wWidth < uniforms.w_shape[3]; wWidth++) {
            let xWidth = xRCCorner.y + wWidth * uniforms.dilations[1];
            if (xWidth < 0u || xWidth >= uniforms.x_shape[3]) {
              continue;
            }

            let xVal = ${T.get("batch","input_channel","xHeight","xWidth")};
            let wVal = ${I.get("output_channel","wInChannel","wHeight","wWidth")};
            value += xVal * wVal;
          }
        }
      }
      `;return`
  ${E.registerUniforms(O).declareVariables(...A,v)}

  ${E.mainStart()}
    ${E.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}

    let outputIndices = ${v.offsetToIndices("global_idx")};
    let batch: u32 = outputIndices[0];
    let output_channel: u32 = outputIndices[${u?3:1}];
    let xRCCorner: vec2<u32> = vec2<u32>(outputIndices[${u?1:2}], outputIndices[${u?2:3}]) * uniforms.strides - uniforms.pads;
    let group_id: u32 = output_channel * ${p} / uniforms.output_channels_per_group;
    var in_channel_offset = group_id * uniforms.w_shape[${u?2:1}];

    var value: ${v.type.value} = ${v.type.value}(0);
    ${x}
    ${a}
    ${k}
    ${v.setByOffset("global_idx","value")}
  }`};return{name:"GroupedConv",shaderCache:{hint:`${t.cacheKey}_${p}`,inputDependencies:y},getRunData:()=>({outputs:[{dims:i?i(r):r,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(f/64)},programUniforms:g}),getShaderSource:b}},dw=(e,t,r,i)=>{let n=e.length>2,a=Ke(r[3]),s=Ke(r[2]),o=z.size(r)/a/s,u=[e[0].dims[0],e[0].dims[1],e[0].dims[2],e[0].dims[3]/a],d=[e[1].dims[0],e[1].dims[1],e[1].dims[2],e[1].dims[3]/a],h=[r[0],r[1],r[2],r[3]/a],p=[{type:12,data:o},{type:6,data:[t.strides[0],t.strides[1]]},{type:6,data:[t.pads[0],t.pads[1]]}];Ji(t,p),p.push(...ee(u,d,h));let f=(s-1)*t.strides[1]+d[1],g=y=>{let b=X("output",e[0].dataType,h.length,a),E=ft(b.type.tensor),v=Qi(t,b.type.value,E),w=N("x",e[0].dataType,u.length,a),k=N("w",e[1].dataType,d.length,a),T=[w,k];n&&T.push(N("b",e[2].dataType,e[2].dims,a));let I=n?"value += b[output_channel];":"",A=[{name:"output_size",type:"u32"},{name:"strides",type:"i32",length:2},{name:"pads",type:"i32",length:2}];return en(t,A),`
  ${y.registerUniforms(A).declareVariables(...T,b)}
  ${y.mainStart()}
    ${y.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
    let width0 = uniforms.output_shape[3];
    let output_channel = global_idx % width0;
    var index1 = global_idx / width0;
    let width1 = uniforms.output_shape[2] / ${s}u;
    let col = (index1 % width1) * ${s}u;
    index1 = index1 / width1;
    let row = index1 % uniforms.output_shape[1];
    let batch = index1 / uniforms.output_shape[1];

    let x_corner = vec2<i32>(i32(row), i32(col)) * uniforms.strides - uniforms.pads;

    var x_vals: array<${w.type.value}, ${f}>;
    var values: array<${b.type.value}, ${s}>;
    let input_channel = output_channel;
    // Use constant instead of uniform can give better performance for w's height/width.
    for (var w_height: u32 = 0u; w_height < ${d[0]}; w_height++) {
      let x_height = x_corner.x + i32(w_height);
      if (x_height >= 0 && u32(x_height) < uniforms.x_shape[1]) {
        for (var i = 0; i < ${f}; i++) {
          let x_width = x_corner.y + i;
          if (x_width >= 0 && u32(x_width) < uniforms.x_shape[2]) {
            x_vals[i] = ${w.get("batch","u32(x_height)","u32(x_width)","input_channel")};
          } else {
            x_vals[i] = ${w.type.value}(0);
          }
        }
        for (var w_width: u32 = 0u; w_width < ${d[1]}; w_width++) {
          let w_val = ${k.get("w_height","w_width","0","output_channel")};
          for (var i = 0u; i < ${s}u; i++) {
            values[i] = fma(x_vals[i * u32(uniforms.strides[1]) + w_width], w_val, values[i]);
          }
        }
      }
    }

    for (var i = 0u; i < ${s}u; i++) {
      var value = values[i];
      ${I}
      ${v}
      ${b.set("batch","row","col + i","output_channel","value")};
    }
  }`};return{name:"GroupedConv-Vectorize",shaderCache:{hint:`${t.cacheKey};${a};${s};${f};${d[0]};${d[1]}`,inputDependencies:n?["rank","rank","type"]:["rank","rank"]},getRunData:()=>({outputs:[{dims:i?i(r):r,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(o/64)},programUniforms:p}),getShaderSource:g}}}),V2,io,W2,no,Xd,ld,q2,j2,Yd,o6=M(()=>{"use strict";he(),n6(),a6(),xc(),s6(),rn(),$c(),_i(),V2=(e,t,r,i,n,a)=>{let s=e[0],o=e.slice(a?1:2,a?3:4),u=o.length,d=t[0],h=t.slice(2).map((f,g)=>f+(f-1)*(r[g]-1)),p=o.map((f,g)=>f+i[g]+i[g+u]).map((f,g)=>Math.floor((f-h[g]+n[g])/n[g]));return p.splice(0,0,s),p.splice(a?3:1,0,d),p},io=[2,3,1,0],W2=(e,t)=>{if(!e||e.length!==2&&e.length!==3)throw new Error("Conv requires 2 or 3 inputs");if(e[0].dims.length>5)throw new Error("greater than 5D is not supported");if(e[0].dims.length!==e[1].dims.length)throw new Error("filter does not have same dimension as input");let r=e[0].dims[t.format==="NHWC"?e[0].dims.length-1:1],i=e[1].dims[1]*t.group;if(r!==i)throw new Error("FILTER_IN_CHANNEL should be equal to DATA_CHANNEL");if(e.length===3&&(e[2].dims.length!==1||e[1].dims[0]!==e[2].dims[0]))throw new Error("invalid bias");let n=e[0].dims.length-2;if(t.dilations.length!==n)throw new Error(`dilations should be ${n}D`);if(t.strides.length!==n)throw new Error(`strides should be ${n}D`);if(t.pads.length!==n*2)throw new Error(`pads should be ${n*2}D`);if(t.kernelShape.length!==0&&t.kernelShape.length!==e[1].dims.length-2)throw new Error("invalid kernel shape")},no=(e,t)=>{let r=e.kernelShape.slice();r.length<t[1].dims.length-2&&r.push(...Array(t[1].dims.length-2-r.length).fill(0));for(let a=2;a<t[1].dims.length;++a)r[a-2]===0&&(r[a-2]=t[1].dims[a]);let i=e.pads.slice();go.adjustPadsBasedOnAutoPad(t[0].dims,e.strides,e.dilations,r,i,e.format==="NHWC",e.autoPad);let n=Object.assign({},e);return Object.assign(n,{kernelShape:r,pads:i}),n},Xd=e=>{let t=wc(e),r=e.format,i=["NOTSET","VALID","SAME_UPPER","SAME_LOWER"][e.auto_pad],n=e.dilations,a=e.group,s=e.kernel_shape,o=e.pads,u=e.strides,d=e.w_is_const();return{autoPad:i,format:r,dilations:n,group:a,kernelShape:s,pads:o,strides:u,wIsConst:d,...t,cacheKey:`${e.format};${t.activation};`}},ld=(e,t,r,i)=>{let n=r.format==="NHWC",a=V2(t[0].dims,t[1].dims,r.dilations,r.pads,r.strides,n);if(r.group!==1){let A=[t[0]];if(n){let O=e.kernelCustomData.wT??e.compute(Gt(t[1],io),{inputs:[1],outputs:[r.wIsConst?-2:-1]})[0];r.wIsConst&&!e.kernelCustomData.wT&&(e.kernelCustomData.wT=O),A.push(O)}else A.push(t[1]);t.length===3&&A.push(t[2]),!e.adapterInfo.isArchitecture("ampere")&&n&&t[1].dims[0]===r.group&&t[1].dims[1]===1&&r.dilations[0]===1&&r.dilations[1]===1?e.compute(dw(A,r,a,i),{inputs:A}):e.compute(lw(A,r,a,i),{inputs:A});return}let s=t.length===3,o=t[0].dims[n?1:2],u=t[0].dims[n?2:3],d=t[0].dims[n?3:1],h=t[1].dims[2],p=t[1].dims[3],f=a[n?1:2],g=a[n?2:3],y=a[n?3:1],b=n&&h===o&&p===u&&r.pads[0]===0&&r.pads[1]===0;if(b||h===1&&p===1&&r.dilations[0]===1&&r.dilations[1]===1&&r.strides[0]===1&&r.strides[1]===1&&r.pads[0]===0&&r.pads[1]===0){let A=a[0],O,x,D,V=[];if(n){let ie=e.kernelCustomData.wT??e.compute(Gt(t[1],io),{inputs:[1],outputs:[r.wIsConst?-2:-1]})[0];if(r.wIsConst&&!e.kernelCustomData.wT&&(e.kernelCustomData.wT=ie),b){let ne=o*u*d;O=t[0].reshape([1,A,ne]),x=ie.reshape([1,ne,y]),D=[1,A,y]}else O=t[0].reshape([A,o*u,d]),x=ie.reshape([1,d,y]),D=[A,f*g,y];V.push(O),V.push(x)}else O=t[0].reshape([A,d,o*u]),x=t[1].reshape([1,y,d]),D=[A,y,f*g],V.push(x),V.push(O);s&&V.push(t[2]);let te=D[2],Y=V[0].dims[V[0].dims.length-1];te<8&&Y<8?e.compute(bc(V,r,a,D,n,i),{inputs:V}):e.compute(_o(V,r,a,D,n,i),{inputs:V});return}let E=!0,v=e.kernelCustomData.wT??e.compute(Gt(t[1],io),{inputs:[1],outputs:[r.wIsConst?-2:-1]})[0];r.wIsConst&&!e.kernelCustomData.wT&&(e.kernelCustomData.wT=v);let w=[t[0],v];s&&w.push(t[2]);let k=n?f*g:y,T=n?y:f*g,I=h*p*d;e.compute(sw(w,r,a,k,T,I,s,E,i),{inputs:w})},q2=(e,t)=>{let r=t.format==="NHWC",i=[e.inputs[0].reshape(r?[e.inputs[0].dims[0],1,e.inputs[0].dims[1],e.inputs[0].dims[2]]:[e.inputs[0].dims[0],e.inputs[0].dims[1],1,e.inputs[0].dims[2]]),e.inputs[1].reshape([e.inputs[1].dims[0],e.inputs[1].dims[1],1,e.inputs[1].dims[2]])];e.inputs.length===3&&i.push(e.inputs[2]);let n=[0,t.pads[0],0,t.pads[1]],a=[1].concat(t.strides),s=[1].concat(t.dilations),o=[1].concat(t.kernelShape),u=no({...t,pads:n,strides:a,dilations:s,kernelShape:o},i);ld(e,i,u,d=>r?[d[0],d[2],d[3]]:[d[0],d[1],d[3]])},j2=(e,t,r)=>{let i=r.format==="NHWC"?"channelsLast":"channelsFirst",n=no(r,t),a=r.autoPad==="NOTSET"?r.pads:r.autoPad,s=ow(t[0].dims,t[1].dims,r.strides,r.dilations,a,!1,i);e.compute(uw(t,n,s.outShape,[s.filterDepth,s.filterHeight,s.filterWidth],[s.padInfo.front,s.padInfo.top,s.padInfo.left],i))},Yd=(e,t)=>{if(W2(e.inputs,t),e.inputs[0].dims.length===3)q2(e,t);else if(e.inputs[0].dims.length===5)j2(e,e.inputs,t);else{let r=no(t,e.inputs);ld(e,e.inputs,r)}}}),cw,u6=M(()=>{"use strict";le(),Qr(),he(),pe(),cw=(e,t,r)=>{let i=e.length>2,n=t.outputShape,a=t.format==="NHWC",s=t.group,o=e[1].dims,u=o[2]/s,d=o[3],h=a?Ke(u):1,p=a&&d===1&&u>=4,f=p?Math.floor(u/4)*4:Math.floor(u/h)*h,g=u-f,y=a?Ke(d):1,b=a?d===1?h:y:1,E=z.size(n)/y,v=[Math.ceil(E/64),1,1];xe("verbose",()=>`[conv2d_backprop_webgpu] dispatch = ${v}`);let w=["rank","rank"],k=[t.strides[0],t.strides[1]],T=[t.kernelShape[a?1:2],t.kernelShape[a?2:3]],I=[t.dilations[0],t.dilations[1]],A=[T[0]+(t.dilations[0]<=1?0:(t.kernelShape[a?1:2]-1)*(t.dilations[0]-1)),T[1]+(t.dilations[1]<=1?0:(t.kernelShape[a?2:3]-1)*(t.dilations[1]-1))],O=[A[0]-1-Math.floor((t.pads[0]+t.pads[2])/2),A[1]-1-Math.floor((t.pads[1]+t.pads[3])/2)],x=[{type:12,data:E},{type:12,data:k},{type:12,data:T},{type:12,data:I},{type:12,data:A},{type:6,data:O},{type:12,data:f},{type:12,data:u},{type:12,data:d},...ee(e[0].dims,e[1].dims)];i&&(x.push(...ee(e[2].dims)),w.push("rank")),x.push(...ee(n));let D=V=>{let te=[{name:"output_size",type:"u32"},{name:"strides",type:"u32",length:k.length},{name:"filter_dims",type:"u32",length:T.length},{name:"dilations",type:"u32",length:T.length},{name:"effective_filter_dims",type:"u32",length:A.length},{name:"pads",type:"i32",length:O.length},{name:"input_channels_per_group_int",type:"u32"},{name:"input_channels_per_group",type:"u32"},{name:"output_channels_per_group",type:"u32"}],Y=ft(e[0].dataType),ie=a?1:2,ne=a?2:3,R=a?3:1,F=N("W",e[1].dataType,e[1].dims.length,b),P=N("Dy",e[0].dataType,e[0].dims.length,h),we=[P,F];i&&we.push(N("bias",e[2].dataType,[n[R]].length,y));let oe=X("result",e[0].dataType,n.length,y),ce=()=>{let j="";if(p)h===4?j+=`
        let xValue = ${P.getByOffset("x_offset")};
        let wValue = ${F.getByOffset("w_offset")};
        dotProd = dotProd + dot(xValue, wValue);
        x_offset += 1u;
        w_offset += 1u;`:h===2?j+=`
          dotProd = dotProd + dot(vec4<${Y}>(${P.getByOffset("x_offset")}, ${P.getByOffset("x_offset + 1u")}), vec4<${Y}>(${F.getByOffset("w_offset")}, ${F.getByOffset("w_offset + 1u")}));
          x_offset += 2u;
          w_offset += 2u;`:h===1&&(j+=`
          dotProd = dotProd + dot(vec4<${Y}>(${P.getByOffset("x_offset")}, ${P.getByOffset("x_offset + 1u")}, ${P.getByOffset("x_offset + 2u")}, ${P.getByOffset("x_offset + 3u")}), vec4<${Y}>(${F.getByOffset("w_offset")}, ${F.getByOffset("w_offset + 1u")}, ${F.getByOffset("w_offset + 2u")}, ${F.getByOffset("w_offset + 3u")}));
          x_offset += 4u;
          w_offset += 4u;`);else if(j+=`
                  let xValue = ${a?P.getByOffset(`${P.indicesToOffset(`${P.type.indices}(batch, idyR, idyC, inputChannel)`)} / ${h}`):P.get("batch","inputChannel","idyR","idyC")};
        `,h===1)j+=`
          let w_offset = ${F.indicesToOffset(`${F.type.indices}(u32(wRPerm), u32(wCPerm), inputChannel, wOutChannel)`)};
          let wValue = ${F.getByOffset(`w_offset / ${b}`)};
          dotProd = dotProd + xValue * wValue;`;else for(let K=0;K<h;K++)j+=`
            let wValue${K} = ${F.getByOffset(`${F.indicesToOffset(`${F.type.indices}(u32(wRPerm), u32(wCPerm), inputChannel + ${K}, wOutChannel)`)} / ${b}`)};
            dotProd = dotProd + xValue[${K}] * wValue${K};`;return j},L=()=>{if(g===0)return"";if(!p)throw new Error(`packInputAs4 ${p} is not true.`);let j="";if(h===1){j+="dotProd = dotProd";for(let K=0;K<g;K++)j+=`
            + ${P.getByOffset(`x_offset + ${K}`)} * ${F.getByOffset(`w_offset + ${K}`)}`;j+=";"}else if(h===2){if(g!==2)throw new Error(`Invalid inputChannelsRemainder ${g}.`);j+=`
          let xValue = ${P.getByOffset("x_offset")};
          let wValue = ${F.getByOffset("w_offset")};
          dotProd = dotProd + dot(xValue, wValue);`}return j},H=`
            let outputIndices = ${oe.offsetToIndices(`global_idx * ${y}`)};
            let batch = ${oe.indicesGet("outputIndices",0)};
            let d1 = ${oe.indicesGet("outputIndices",R)};
            let r = ${oe.indicesGet("outputIndices",ie)};
            let c = ${oe.indicesGet("outputIndices",ne)};
            let dyCorner = vec2<i32>(i32(r), i32(c)) - uniforms.pads;
            let dyRCorner = dyCorner.x;
            let dyCCorner = dyCorner.y;
            let groupId = d1 / uniforms.output_channels_per_group;
            let wOutChannel = d1 - groupId * uniforms.output_channels_per_group;
            // Convolve dy(?, ?, d2) with w(:, :, d1, d2) to compute dx(xR, xC, d1).
            // ? = to be determined. : = across all values in that axis.
            var dotProd = ${oe.type.value}(0.0);
            var wR: u32 = 0;
            if (uniforms.dilations.x == 1) {
              // Minimum wR >= 0 that satisfies (dyRCorner + wR) % (uniforms.strides.x) == 0
              wR = u32(((dyRCorner + i32(uniforms.strides.x) - 1) / i32(uniforms.strides.x)) * i32(uniforms.strides.x) - dyRCorner);
            }
            for (; wR < uniforms.effective_filter_dims.x; wR = wR + 1) {
              if (wR % uniforms.dilations.x != 0) {
                continue;
              }
              let dyR = (${Y}(dyRCorner) + ${Y}(wR)) / ${Y}(uniforms.strides[0]);
              let wRPerm = uniforms.filter_dims.x - 1 - wR / uniforms.dilations.x;
              if (dyR < 0.0 || dyR >= ${Y}(uniforms.Dy_shape[${ie}]) || fract(dyR) > 0.0 ||
                  wRPerm < 0) {
                continue;
              }
              let idyR: u32 = u32(dyR);
              var wC: u32 = 0;
              if (uniforms.dilations.y == 1) {
                // Minimum wC >= 0 that satisfies (dyCCorner + wC) % (uniforms.strides.y) == 0
                wC = u32(((dyCCorner + i32(uniforms.strides.y) - 1) / i32(uniforms.strides.y)) * i32(uniforms.strides.y) - dyCCorner);
              }
              for (; wC < uniforms.effective_filter_dims.y; wC = wC + 1) {
                if (wC % uniforms.dilations.y != 0) {
                  continue;
                }
                let dyC = (${Y}(dyCCorner) + ${Y}(wC)) / ${Y}(uniforms.strides.y);
                let wCPerm = uniforms.filter_dims.y - 1 - wC / uniforms.dilations.y;
                if (dyC < 0.0 || dyC >= ${Y}(uniforms.Dy_shape[${ne}]) ||
                    fract(dyC) > 0.0 || wCPerm < 0) {
                  continue;
                }
                let idyC: u32 = u32(dyC);
                var inputChannel = groupId * uniforms.input_channels_per_group;
                ${p?`
                var x_offset = ${P.indicesToOffset(`${P.type.indices}(batch, idyR, idyC, inputChannel)`)} / ${h};
                var w_offset = ${F.indicesToOffset(`${F.type.indices}(wRPerm, wCPerm, inputChannel, wOutChannel)`)} / ${b};
                  `:""}
                for (var d2: u32 = 0; d2 < uniforms.input_channels_per_group_int; d2 = d2 + ${p?4:h}) {
                  ${ce()}
                  inputChannel = inputChannel + ${p?4:h};
                }
                ${L()}
                wC = wC + uniforms.strides.y - 1;
              }
              wR = wR + uniforms.strides[0] - 1;
            }
            let value = dotProd${i?` + bias[d1 / ${y}]`:""};
            ${oe.setByOffset("global_idx","value")};
          `;return`
    ${V.registerUniforms(te).declareVariables(...we,oe)}
      ${V.mainStart()}
      ${V.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")};
    ${H}}`};return{name:"ConvTranspose2D",shaderCache:{hint:`${t.cacheKey};${h}${b}${y}${p}${g}`,inputDependencies:w},getRunData:()=>({dispatchGroup:{x:v[0],y:v[1],z:v[2]},outputs:[{dims:r?r(n):n,dataType:e[0].dataType}],programUniforms:x}),getShaderSource:D}}}),H2,K2,X2,dd,hw,Y2,cd,Z2,pw,l6=M(()=>{"use strict";u6(),rn(),_i(),H2=(e,t,r,i,n,a)=>(e-1)*t+r+(i-1)*n+1-a,K2=(e,t,r,i,n)=>{let a=Math.floor(e/2);t==="SAME_UPPER"?(r[i]=a,r[n]=e-a):t==="SAME_LOWER"&&(r[i]=e-a,r[n]=a)},X2=(e,t,r,i,n,a,s,o,u,d)=>{let h=e.length-2,p=d.length===0;u.length<h&&u.push(...Array(h-u.length).fill(0));let f=e[0],g=t[o?3:1]*n;for(let y=0,b=e.length-h-(o?1:0);y<h;++y,++b){let E=e[b],v=p?E*s[y]:d[y],w=H2(E,s[y],a[y],t[b],r[y],v);K2(w,i,a,y,y+h),p&&d.push(s[y]*(E-1)+u[y]+(t[b]-1)*r[y]+1-a[y]-a[y+h])}d.splice(0,0,f),d.splice(o?3:1,0,g)},dd=(e,t)=>{let r=e.kernelShape.slice();if(e.kernelShape.length===0||e.kernelShape.reduce((p,f)=>p*f,1)===0){r.length=0;for(let p=2;p<t[1].dims.length;++p)r.push(t[1].dims[p])}let i=e.format==="NHWC";r.splice(0,0,t[1].dims[0]),r.splice(i?3:1,0,t[1].dims[1]);let n=e.pads.slice(),a=e.outputShape.slice(),s=e.outputPadding.slice(),o=t[0].dims,u=e.dilations.slice();if(u.reduce((p,f)=>p+f,0)===0){let p=t[0].dims.length-2;u=new Array(p).fill(1)}let d=e.strides.slice();if(d.reduce((p,f)=>p+f,0)===0){let p=t[0].dims.length-2;d=new Array(p).fill(1)}X2(o,r,u,e.autoPad,e.group,n,d,i,s,a);let h=Object.assign({},e);return Object.assign(h,{kernelShape:r,pads:n,outputPadding:s,outputShape:a,dilations:u,strides:d}),h},hw=e=>{let t=wc(e),r=e.format,i=["NOTSET","VALID","SAME_UPPER","SAME_LOWER"][typeof e.autoPad>"u"?0:e.autoPad],n=e.dilations,a=e.group??1,s=e.kernelShape,o=e.pads,u=e.strides,d=e.wIsConst(),h=e.outputPadding,p=e.outputShape;return{autoPad:i,format:r,dilations:n,group:a,kernelShape:s,outputPadding:h,outputShape:p,pads:o,strides:u,wIsConst:d,...t,cacheKey:`${e.format};${t.activation};`}},Y2=(e,t)=>{if(!e||e.length!==2&&e.length!==3)throw new Error("Conv requires 2 or 3 inputs");if(e[0].dims.length!==4&&e[0].dims.length!==3)throw new Error("currently only support 2-dimensional conv");if(e[0].dims.length!==e[1].dims.length)throw new Error("filter does not have same dimension as input");let r=e[0].dims[t.format==="NHWC"?e[0].dims.length-1:1],i=e[1].dims[0];if(r!==i)throw new Error("FILTER_IN_CHANNEL should be equal to DATA_CHANNEL");let n=e[1].dims[1]*t.group;if(e.length===3&&(e[2].dims.length!==1||e[2].dims[0]!==n))throw new Error("invalid bias");let a=e[0].dims.length-2;if(t.dilations.reduce((s,o)=>s+o,0)>0&&t.dilations.length!==a)throw new Error(`dilations should be ${a}D`);if(t.strides.reduce((s,o)=>s+o,0)>0&&t.strides.length!==a)throw new Error(`strides should be ${a}D`);if(t.pads.reduce((s,o)=>s+o,0)>0&&t.pads.length!==a*2)throw new Error(`pads should be ${a*2}D`);if(t.outputPadding.length!==a&&t.outputPadding.length!==0)throw new Error(`output_padding should be ${a}D`);if(t.kernelShape.reduce((s,o)=>s+o,0)>0&&t.kernelShape.length!==0&&t.kernelShape.length!==e[1].dims.length-2)throw new Error("invalid kernel shape");if(t.outputShape.length!==0&&t.outputShape.length!==e[0].dims.length-2)throw new Error("invalid output shape")},cd=(e,t,r,i)=>{let n=e.kernelCustomData.wT??e.compute(Gt(t[1],[2,3,0,1]),{inputs:[1],outputs:[r.wIsConst?-2:-1]})[0];r.wIsConst&&!e.kernelCustomData.wT&&(e.kernelCustomData.wT=n);let a=[t[0],n];t.length===3&&a.push(t[2]),e.compute(cw(a,r,i),{inputs:a})},Z2=(e,t)=>{let r=t.format==="NHWC",i=[e.inputs[0].reshape(r?[e.inputs[0].dims[0],1,e.inputs[0].dims[1],e.inputs[0].dims[2]]:[e.inputs[0].dims[0],e.inputs[0].dims[1],1,e.inputs[0].dims[2]]),e.inputs[1].reshape([e.inputs[1].dims[0],e.inputs[1].dims[1],1,e.inputs[1].dims[2]])];e.inputs.length===3&&i.push(e.inputs[2]);let n=t.kernelShape;(n.length===0||n[0]===0)&&(n=[e.inputs[1].dims[2]]);let a=t.dilations;(a.length===0||a[0]===0)&&(a=[1]);let s=t.strides;(s.length===0||s[0]===0)&&(s=[1]);let o=t.pads;o.length===0&&(o=[0,0]),o=[0,o[0],0,o[1]],s=[1].concat(s),a=[1].concat(a),n=[1].concat(n);let u=t.outputPadding;u=[0].concat(u);let d=dd({...t,pads:o,strides:s,dilations:a,kernelShape:n,outputPadding:u},i);cd(e,i,d,h=>r?[h[0],h[2],h[3]]:[h[0],h[1],h[3]])},pw=(e,t)=>{if(Y2(e.inputs,t),e.inputs[0].dims.length===3)Z2(e,t);else{let r=dd(t,e.inputs);cd(e,e.inputs,r)}}}),Q2,fw,mw,d6=M(()=>{"use strict";le(),he(),Xe(),pe(),Q2=(e,t,r,i)=>{let n=z.size(t),a=t.length,s=N("input",e,a),o=X("output",e,a),u=r.dataType===6?r.getInt32Array()[0]:Number(r.getBigInt64Array()[0]),d=z.normalizeAxis(u,a),h=p=>{let f=` i32(${s.indicesGet("inputIndices","uniforms.axis")}) `,g=Z("uniforms.input_shape","uniforms.axis",a),y=i.reverse?f+(i.exclusive?" + 1":""):"0",b=i.reverse?g:f+(i.exclusive?"":" + 1");return`
                ${p.registerUniform("outputSize","u32").registerUniform("axis","u32").declareVariables(s,o)}
                ${p.mainStart()}
                  ${p.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}
                  var inputIndices = ${o.offsetToIndices("global_idx")};
                  var sum = ${o.type.value}(0);
                  let first : i32 = ${y};
                  let last : i32 = ${b};
                  for (var i : i32 = first; i < last; i++) {
                    ${s.indicesSet("inputIndices","uniforms.axis","u32(i)")};
                    sum = sum + ${s.getByIndices("inputIndices")};
                  }
                  ${o.setByOffset("global_idx","sum")};
                }`};return{name:"CumSum",shaderCache:{hint:i.cacheKey,inputDependencies:["rank"]},getRunData:()=>({outputs:[{dims:t,dataType:e}],dispatchGroup:{x:Math.ceil(n/64)},programUniforms:[{type:12,data:n},{type:12,data:d},...ee(t,t)]}),getShaderSource:h}},fw=(e,t)=>{let r=e.inputs[0].dims,i=e.inputs[0].dataType,n=e.inputs[1];e.compute(Q2(i,r,n,t),{inputs:[0]})},mw=e=>{let t=e.exclusive===1,r=e.reverse===1;return Ce({exclusive:t,reverse:r})}}),J2,eg,tg,gw,yw,c6=M(()=>{"use strict";le(),he(),Xe(),pe(),J2=e=>{if(!e||e.length!==1)throw new Error("DepthToSpace requires 1 input.");if(e[0].dims.length!==4)throw new Error("DepthToSpace requires 4D input.")},eg=(e,t,r,i)=>{let n=[];n.push(`fn perm(i: ${i.type.indices}) -> ${r.type.indices} {
    var a: ${r.type.indices};`);for(let a=0;a<t;++a)n.push(r.indicesSet("a",e[a],`i[${a}]`));return n.push("return a;}"),n.join(`
`)},tg=(e,t)=>{let r,i,n,a,s,o,u=t.format==="NHWC",d=t.blocksize,h=t.mode==="DCR";u?([r,i,n,a]=e.dims,s=h?[r,i,n,d,d,a/d**2]:[r,i,n,a/d**2,d,d],o=h?[0,1,3,2,4,5]:[0,1,4,2,5,3]):([r,i,n,a]=[e.dims[0],e.dims[2],e.dims[3],e.dims[1]],s=h?[r,d,d,a/d**2,i,n]:[r,a/d**2,d,d,i,n],o=h?[0,3,4,1,5,2]:[0,1,4,2,5,3]);let p=e.reshape(s),f=p.dims.length,g=e.dataType,y=N("a",g,f),b=X("output",g,f),E=v=>`
  ${v.registerUniform("output_size","u32").declareVariables(y,b)}

  ${eg(o,f,y,b)}

  ${v.mainStart()}
    ${v.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}

    let indices = ${b.offsetToIndices("global_idx")};
    let aIndices = perm(indices);

    ${b.setByOffset("global_idx",y.getByIndices("aIndices"))}
  }`;return{name:"DepthToSpace",shaderCache:{hint:`${e.dims};${t.blocksize};${t.mode}`,inputDependencies:["rank"]},getRunData:v=>{let w=u?[r,i*d,n*d,a/d**2]:[r,a/d**2,i*d,n*d],k=z.size(w),T=p.dims,I=z.sortBasedOnPerm(T,o);return{outputs:[{dims:w,dataType:v[0].dataType}],dispatchGroup:{x:Math.ceil(k/64)},programUniforms:[{type:12,data:k},...ee(T,I)]}},getShaderSource:E}},gw=(e,t)=>{J2(e.inputs),e.compute(tg(e.inputs[0],t))},yw=e=>Ce({blocksize:e.blocksize,mode:e.mode,format:e.format})}),Xr,$a,ao,hd,fi,rg,ig,ng,pd,fd,md,ag,sg,gd,og,_w,ww,h6=M(()=>{"use strict";le(),he(),Xe(),pe(),Xr=256,$a=512,ao=2*Math.PI,hd=e=>{let t=[],r=e;for(let i of[4,2,3,5])for(;r%i===0;)t.push(i),r/=i;return r===1?t:void 0},fi=e=>{let t=e.toPrecision(9);return/[.eE]/.test(t)?t:`${t}.0`},rg=(e,t,r,i,n)=>{let a=r/e,s=$a-i,o=d=>`smem[${s}u + base + ${d*t}u]`,u=`  for (var t = local_idx; t < ${a}u; t += ${Xr}u) {
`;u+=`    let twiddleIndex = t % ${t}u;
    let angleUnit = f32(twiddleIndex);
`,u+=`    var leg: array<vec2<f32>, 5>;
`;for(let d=0;d<e;d++){let h=`${i}u + t + ${d*a}u`;if(d===0)u+=`    leg[0] = smem[${h}];
`;else{let p=n*ao*d/(e*t);u+=`    { let a = ${fi(p)} * angleUnit; leg[${d}] = cmul(smem[${h}], vec2<f32>(cos(a), sin(a))); }
`}}if(u+=`    let base = (t / ${t}u) * ${t*e}u + twiddleIndex;
`,e===2)u+=`    ${o(0)} = leg[0] + leg[1];
    ${o(1)} = leg[0] - leg[1];
`;else if(e===4){let d=n<0?"vec2<f32>(oddDiff.y, -oddDiff.x)":"vec2<f32>(-oddDiff.y, oddDiff.x)";u+=`    let evenSum = leg[0] + leg[2]; let evenDiff = leg[0] - leg[2];
`,u+=`    let oddSum = leg[1] + leg[3]; let oddDiff = leg[1] - leg[3];
`,u+=`    let oddRot = ${d};
`,u+=`    ${o(0)} = evenSum + oddSum;
    ${o(1)} = evenDiff + oddRot;
`,u+=`    ${o(2)} = evenSum - oddSum;
    ${o(3)} = evenDiff - oddRot;
`}else for(let d=0;d<e;d++){let h=["leg[0]"];for(let p=1;p<e;p++){let f=n*ao*(p*d)/e,g=fi(Math.cos(f)),y=fi(Math.sin(f));h.push(`vec2<f32>(leg[${p}].x*${g} - leg[${p}].y*${y}, leg[${p}].x*${y} + leg[${p}].y*${g})`)}u+=`    ${o(d)} = ${h.join(" + ")};
`}return`${u}  }
  workgroupBarrier();
`},ig=(e,t,r)=>{let i="",n=1,a=0;for(let s of e)i+=rg(s,n,t,a,r),n*=s,a=$a-a;return{code:i,resultOffset:a}},ng=(e,t,r,i,n)=>{let a=e.dims,s=a.length,o=a[s-1],u=a[t],d=r&&i?(u-1)*2:u;n!==void 0&&(d=n);let h=r&&i?1:2,p=i&&!r?Math.floor(d/2)+1:d,f=a.slice();f[t]=p,f[s-1]=h;let g=1;for(let b=t+1;b<s-1;b++)g*=a[b];let y=z.size(a)/o/u;return{dataType:e.dataType,outputDims:f,length:d,signalLength:u,inner:g,batch:y,inputComponents:o,outputComponents:h,outputLength:p,inverse:r,onesided:i}},pd=(e,t)=>[t,e.length,e.inputComponents,e.outputComponents,e.inverse,e.onesided].join(";"),fd=e=>[{type:12,data:e.batch},{type:12,data:e.signalLength},{type:12,data:e.inner},{type:12,data:e.outputLength}],md=(e,t,r)=>e.registerUniform("batch","u32").registerUniform("signalLength","u32").registerUniform("inner","u32").registerUniform("outputLength","u32").declareVariables(t,r),ag=e=>{let{dataType:t,length:r,inputComponents:i,outputComponents:n,inverse:a,onesided:s}=e,o=pt(t),u=a?1:-1,d=a?1/r:1,h=hd(r),p=f=>{let g=N("x",t,[1]),y=X("y",t,[1]),b=I=>{let A=`inBase + (${I}) * uniforms.inner * ${i}u`,O=`f32(${g.getByOffset(A)})`,x=i===2?`f32(${g.getByOffset(`${A} + 1u`)})`:"0.0";return`vec2<f32>(${O}, ${x})`},E;if(a&&s){let I=Math.floor(r/2)+1,A=r%2===0?`select(provided, provided - 1u, provided == ${I}u)`:"provided";E=`
    let provided = min(uniforms.signalLength, ${I}u);
    for (var i = local_idx; i < ${r}u; i += ${Xr}u) {
      if (i < provided) { smem[i] = ${b("i")}; } else { smem[i] = vec2<f32>(0.0); }
    }
    workgroupBarrier();
    for (var k = local_idx + 1u; k < ${A}; k += ${Xr}u) {
      let h = smem[k];
      smem[${r}u - k] = vec2<f32>(h.x, -h.y);
    }
    workgroupBarrier();`}else E=`
    let loadCount = min(uniforms.signalLength, ${r}u);
    for (var i = local_idx; i < ${r}u; i += ${Xr}u) {
      if (i < loadCount) { smem[i] = ${b("i")}; } else { smem[i] = vec2<f32>(0.0); }
    }
    workgroupBarrier();`;let{code:v,resultOffset:w}=ig(h,r,u),k=d===1?`smem[${w}u + i]`:`smem[${w}u + i] * ${fi(d)}`,T=n===2?y.setByOffset("off + 1u",`${o}(v.y)`):"";return`
  ${md(f,g,y)}
  var<workgroup> smem: array<vec2<f32>, ${2*$a}>;
  fn cmul(a: vec2<f32>, b: vec2<f32>) -> vec2<f32> {
    return vec2<f32>(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x);
  }
  ${f.mainStart(Xr)}
    let row = workgroup_index;
    if (row >= uniforms.batch) { return; }
    let outer = row / uniforms.inner;
    let within = row % uniforms.inner;
    let inBase = (outer * uniforms.signalLength * uniforms.inner + within) * ${i}u;
    let outBase = (outer * uniforms.outputLength * uniforms.inner + within) * ${n}u;
    ${E}
${v}    for (var i = local_idx; i < uniforms.outputLength; i += ${Xr}u) {
      let v = ${k};
      let off = outBase + i * uniforms.inner * ${n}u;
      ${y.setByOffset("off",`${o}(v.x)`)}
      ${T}
    }
  }`};return{name:"DFT",shaderCache:{hint:pd(e,"fft"),inputDependencies:["type"]},getShaderSource:p,getRunData:()=>({outputs:[{dims:e.outputDims,dataType:t}],programUniforms:fd(e),dispatchGroup:{x:e.batch}})}},sg=e=>{let{dataType:t,length:r,inputComponents:i,outputComponents:n,inverse:a,onesided:s}=e,o=pt(t),u=a?1:-1,d=a?1/r:1,h=p=>{let f=N("x",t,[1]),g=X("y",t,[1]),y=k=>{let T=`inBase + (${k}) * uniforms.inner * ${i}u`,I=`f32(${f.getByOffset(T)})`,A=i===2?`f32(${f.getByOffset(`${T} + 1u`)})`:"0.0";return`vec2<f32>(${I}, ${A})`},b=a&&s?`fn spectrum(inBase: u32, k: u32) -> vec2<f32> {
    let provided = min(uniforms.signalLength, ${Math.floor(r/2)+1}u);
    if (k < provided) { return ${y("k")}; }
    let m = ${r}u - k;
    if (m < provided) {
      let h = ${y("m")};
      return vec2<f32>(h.x, -h.y);
    }
    return vec2<f32>(0.0, 0.0);
  }`:`fn spectrum(inBase: u32, n: u32) -> vec2<f32> {
    if (n < uniforms.signalLength) { return ${y("n")}; }
    return vec2<f32>(0.0, 0.0);
  }`,E=`
      let angle = ${fi(u*ao)} * f32(knMod) / ${fi(r)};
      acc += cmul(spectrum(inBase, n), vec2<f32>(cos(angle), sin(angle)));
      knMod += k;
      if (knMod >= ${r}u) { knMod -= ${r}u; }`,v=n===2?g.setByOffset("off + 1u",`${o}(v.y)`):"",w=d===1?"acc":`acc * ${fi(d)}`;return`
  ${md(p,f,g)}
  fn cmul(a: vec2<f32>, b: vec2<f32>) -> vec2<f32> {
    return vec2<f32>(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x);
  }
  ${b}
  ${p.mainStart(Xr)}
    let row = workgroup_index;
    if (row >= uniforms.batch) { return; }
    let outer = row / uniforms.inner;
    let within = row % uniforms.inner;
    let inBase = (outer * uniforms.signalLength * uniforms.inner + within) * ${i}u;
    let outBase = (outer * uniforms.outputLength * uniforms.inner + within) * ${n}u;
    for (var k = local_idx; k < uniforms.outputLength; k += ${Xr}u) {
      var acc = vec2<f32>(0.0, 0.0);
      var knMod = 0u;
      for (var n = 0u; n < ${r}u; n++) {${E}
      }
      let v = ${w};
      let off = outBase + k * uniforms.inner * ${n}u;
      ${g.setByOffset("off",`${o}(v.x)`)}
      ${v}
    }
  }`};return{name:"DFT",shaderCache:{hint:pd(e,"direct"),inputDependencies:["type"]},getShaderSource:h,getRunData:()=>({outputs:[{dims:e.outputDims,dataType:t}],programUniforms:fd(e),dispatchGroup:{x:e.batch}})}},gd=e=>{if(!e||e.dataType===0)return;if(z.size(e.dims)!==1)throw new Error("DFT optional scalar inputs must have exactly 1 element.");if(e.dataType===6)return e.getInt32Array()[0];let t=Number(e.getBigInt64Array()[0]);if(!Number.isSafeInteger(t))throw new Error("DFT optional scalar inputs are out of JavaScript safe integer range.");return t},og=e=>{if(!e||e.length<1)throw new Error("DFT requires at least 1 input.");let t=e[0].dims;if(t.length<2)throw new Error("DFT input must have at least 2 dimensions.");let r=t[t.length-1];if(r!==1&&r!==2)throw new Error("DFT input's innermost dimension must be 1 (real) or 2 (complex).")},_w=(e,t)=>{og(e.inputs);let r=e.inputs[0],i=r.dims.length,n=t.inverse!==0,a=t.onesided!==0,s=gd(e.inputs[1]);if(s!==void 0&&s<=0)throw new Error("dft_length must be greater than zero.");let o=z.normalizeAxis(gd(e.inputs[2])??t.axis,i);if(o===i-1)throw new Error("DFT axis must refer to a signal dimension, not the innermost (real/imaginary) dimension.");if(n&&a&&r.dims[i-1]!==2)throw new Error("Inverse one-sided DFT (IRFFT) requires complex-valued input (innermost dimension 2).");let u=ng(r,o,n,a,s);if(u.length<=0)throw new Error(`Invalid DFT length: ${u.length}`);let d=u.length<=$a&&hd(u.length)!==void 0?ag(u):sg(u);e.compute(d,{inputs:[0]})},ww=e=>Ce({axis:e.axis??1,inverse:e.inverse??0,onesided:e.onesided??0})}),so,xa,yd,ug,lg,dg,cg,_d,hg,vw,bw,p6=M(()=>{"use strict";le(),he(),Xe(),pe(),so="[a-zA-Z]|\\.\\.\\.",xa="("+so+")+",yd="^"+xa+"$",ug="("+xa+",)*"+xa,lg="^"+ug+"$",dg=class{constructor(e=-1){this.symbolToIndices=new Map,this.inputIndex=e}addSymbol(e,t){let r=this.symbolToIndices.get(e);r===void 0?r=[t]:r.push(t),this.symbolToIndices.set(e,r)}},cg=class{constructor(e,t){this.equation=t,this.hasEllipsis=!1,this.symbolToInfo=new Map,this.lhs=new Array,this.outputDims=[];let[r,i]=t.includes("->")?t.split("->",2):[t,""];if(!r.match(RegExp(lg)))throw new Error("Invalid LHS term");if(r.split(",").forEach((n,a)=>{let s=e[a].dims.slice();if(!n.match(RegExp(yd)))throw new Error("Invalid LHS term");let o=this.processTerm(n,!0,s,a);this.lhs.push(o)}),i==="")i+=[...this.symbolToInfo.entries()].filter(([n,a])=>a.count===1||n==="...").map(([n])=>n).join("");else if(!i.match(RegExp(xa)))throw new Error("Invalid RHS");i.match(RegExp(so,"g"))?.forEach(n=>{if(n==="...")this.outputDims=this.outputDims.concat(this.ellipsisDims);else{let a=this.symbolToInfo.get(n);if(a===void 0)throw new Error("Invalid RHS symbol");this.outputDims.push(a.dimValue)}}),this.rhs=this.processTerm(i,!1,this.outputDims)}addSymbol(e,t,r){let i=this.symbolToInfo.get(e);if(i!==void 0){if(i.dimValue!==t&&i.count!==1)throw new Error("Dimension mismatch");i.count++,i.inputIndices.push(r)}else i={count:1,dimValue:t,inputIndices:[r]};this.symbolToInfo.set(e,i)}processTerm(e,t,r,i=-1){let n=r.length,a=!1,s=[],o=0;if(!e.match(RegExp(yd))&&!t&&e!=="")throw new Error("Invalid LHS term");let u=e.match(RegExp(so,"g")),d=new dg(i);return u?.forEach((h,p)=>{if(h==="..."){if(a)throw new Error("Only one ellipsis is allowed per input term");a=!0;let f=n-u.length+1;if(f<0)throw new Error("Ellipsis out of bounds");if(s=r.slice(o,o+f),this.hasEllipsis){if(this.ellipsisDims.length!==s.length||this.ellipsisDims.toString()!==s.toString())throw new Error("Ellipsis dimensions mismatch")}else if(t)this.hasEllipsis=!0,this.ellipsisDims=s;else throw new Error("Ellipsis must be specified in the LHS");for(let g=0;g<s.length;g++){let y=String.fromCharCode(48+g);d.addSymbol(y,p+g),this.addSymbol(y,r[o++],i)}}else d.addSymbol(h,p+(this.hasEllipsis?this.ellipsisDims.length-1:0)),this.addSymbol(h,r[o++],i)}),d}},_d=e=>e+"_max",hg=(e,t,r,i)=>{let n=e.map(d=>d.length).map((d,h)=>N(`input${h}`,t,d)),a=z.size(i),s=X("output",t,i.length),o=[...r.symbolToInfo.keys()].filter(d=>!r.rhs.symbolToIndices.has(d)),u=d=>{let h=[],p="var prod = 1.0;",f="var sum = 0.0;",g="sum += prod;",y=[],b=[],E=[],v=[],w=r.symbolToInfo.size===r.rhs.symbolToIndices.size;r.symbolToInfo.forEach((T,I)=>{if(r.rhs.symbolToIndices.has(I)){let A=r.rhs.symbolToIndices.get(I)?.[0];A!==void 0&&r.lhs.forEach((O,x)=>{if(T.inputIndices.includes(x)){let D=O.symbolToIndices.get(I);if(D===void 0)throw new Error("Invalid symbol error");D.forEach(V=>{h.push(`${n[x].indicesSet(`input${x}Indices`,V,s.indicesGet("outputIndices",A))}`)})}})}else r.lhs.forEach((A,O)=>{if(T.inputIndices.includes(O)){let x=A.symbolToIndices.get(I);if(x===void 0)throw new Error("Invalid symbol error");x.forEach(D=>{y.push(`${n[O].indicesSet(`input${O}Indices`,D,`${I}`)}`)}),v.push(`prod *= ${n[O].getByIndices(`input${O}Indices`)};`)}}),b.push(`for(var ${I}: u32 = 0; ${I} < uniforms.${_d(I)}; ${I}++) {`),E.push("}")});let k=w?[...h,`let sum = ${n.map((T,I)=>T.getByIndices(`input${I}Indices`)).join(" * ")};`]:[...h,f,...b,...y,p,...v,g,...E];return`
            ${d.registerUniforms(o.map(T=>({name:`${_d(T)}`,type:"u32"}))).registerUniform("outputSize","u32").declareVariables(...n,s)}

            ${d.mainStart()}
            ${d.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}
            var outputIndices = ${s.offsetToIndices("global_idx")};
            ${n.map((T,I)=>`var input${I}Indices: ${n[I].type.indices};`).join(`
`)}
            ${k.join(`
`)};
            ${s.setByOffset("global_idx","sum")};
          }`};return{name:"Einsum",shaderCache:{hint:r.equation,inputDependencies:e.map(()=>"rank")},getRunData:()=>{let d=o.filter(p=>r.symbolToInfo.has(p)).map(p=>({type:12,data:r.symbolToInfo.get(p)?.dimValue||0}));d.push({type:12,data:a});let h=e.map((p,f)=>[...ee(p)]).reduce((p,f)=>p.concat(f),d);return h.push(...ee(i)),{outputs:[{dims:i,dataType:t}],dispatchGroup:{x:Math.ceil(a/64)},programUniforms:h}},getShaderSource:u}},vw=(e,t)=>{let r=new cg(e.inputs,t.equation),i=r.outputDims,n=e.inputs.map((a,s)=>a.dims);e.compute(hg(n,e.inputs[0].dataType,r,i))},bw=e=>{let t=e.equation.replace(/\s+/g,"");return Ce({equation:t})}}),pg,wd,fg,mg,$w,f6=M(()=>{"use strict";le(),he(),pe(),pg=e=>{if(!e||e.length!==2)throw new Error("Expand requires 2 input.");let t=e[0].dims,r=Array.from(e[1].getBigInt64Array(),Number),i=r.length<t.length?0:r.length-t.length,n=t.length<r.length?0:t.length-r.length;for(;i<r.length&&n<t.length;++i,++n)if(r[i]!==t[n]&&r[i]!==1&&t[n]!==1)throw new Error("Expand requires shape to be broadcastable to input")},wd=(e,t)=>{let r=e.length-t.length,i=[];for(let n=0;n<r;++n)i.push(e[n]);for(let n=0;n<t.length;++n)i.push(t[n]===1?e[n+r]:t[n]);return i},fg=(e,t)=>e.length>t.length?wd(e,t):wd(t,e),mg=e=>{let t=e[0].dims,r=Array.from(e[1].getBigInt64Array(),Number),i=fg(t,r),n=e[0].dataType,a=n===9||z.size(t)===1,s=n===9||t.length>0&&t[t.length-1]%4===0?4:1,o=a||i.length>0&&i[i.length-1]%4===0?4:1,u=Math.ceil(z.size(i)/o),d=p=>{let f=N("input",n,t.length,s),g=X("output",n,i.length,o),y;if(n===9){let b=(E,v,w="")=>`
          let outputIndices${v} = ${g.offsetToIndices(`outputOffset + ${v}u`)};
          let offset${v} = ${f.broadcastedIndicesToOffset(`outputIndices${v}`,g)};
          let index${v} = offset${v} / 4u;
          let component${v} = offset${v} % 4u;
          ${E}[${v}] = ${w}(${f.getByOffset(`index${v}`)}[component${v}]);
        `;y=`
        let outputOffset = global_idx * ${o};
        var data = vec4<u32>(0);
        ${b("data",0,"u32")}
        ${b("data",1,"u32")}
        ${b("data",2,"u32")}
        ${b("data",3,"u32")}
        ${g.setByOffset("global_idx","data")}
      }`}else y=`
        let outputIndices = ${g.offsetToIndices(`global_idx * ${o}`)};
        let inputOffset = ${f.broadcastedIndicesToOffset("outputIndices",g)};
        let data = ${g.type.value}(${f.getByOffset(`inputOffset / ${s}`)});
        ${g.setByOffset("global_idx","data")}
      }`;return`
    ${p.registerUniform("vec_size","u32").declareVariables(f,g)}
    ${p.mainStart()}
    ${p.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.vec_size")}
    ${y}`},h=[{type:12,data:u},...ee(t,i)];return{name:"Expand",shaderCache:{hint:`${i.length};${s}${o}`,inputDependencies:["rank"]},getShaderSource:d,getRunData:()=>({outputs:[{dims:i,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(u/64)},programUniforms:h})}},$w=e=>{pg(e.inputs),e.compute(mg(e.inputs),{inputs:[0]})}}),gg,xw,m6=M(()=>{"use strict";le(),he(),pe(),_c(),gg=e=>{let t=e[0].dataType,r=z.size(e[0].dims),i=z.size(e[1].dims),n=i%4===0,a=s=>{let o=N("x",t,[1],4),u=N("bias",t,[1],4),d=X("y",t,[1],4),h=[{name:"output_vec_size",type:"u32"},{name:"bias_size",type:"u32"}],p=g=>`
      let bias${g}_offset: u32 = (global_idx * 4 + ${g}) % uniforms.bias_size;
      let bias${g} = ${u.getByOffset(`bias${g}_offset / 4`)}[bias${g}_offset % 4];`,f=n?`
      let bias = ${u.getByOffset("global_idx % (uniforms.bias_size / 4)")};`:`${p(0)}${p(1)}${p(2)}${p(3)}
      let bias = ${o.type.value}(bias0, bias1, bias2, bias3);`;return`${s.registerUniforms(h).declareVariables(o,u,d)}

    ${qd(pt(t))}

    ${s.mainStart(Ln)}
      ${s.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_vec_size")}

      let x = ${o.getByOffset("global_idx")};
      ${f}
      let x_in = x + bias;
      ${d.setByOffset("global_idx",jd("x_in"))}
    }`};return{name:"FastGeluWithBias",shaderCache:{hint:`${n}`,inputDependencies:["type","type"]},getShaderSource:a,getRunData:s=>({outputs:[{dims:s[0].dims,dataType:s[0].dataType}],programUniforms:[{type:12,data:Math.ceil(r/4)},{type:12,data:i}],dispatchGroup:{x:Math.ceil(r/Ln/4)}})}},xw=e=>{e.inputs.length<2||z.size(e.inputs[1].dims)===0?F_(e):e.compute(gg(e.inputs))}}),yg,_g,Ew,kw,g6=M(()=>{"use strict";le(),he(),Xe(),pe(),yg=e=>{if(!e||e.length!==2)throw new Error("Gather requires 2 inputs.")},_g=(e,t)=>{let r=e[0].dims,i=e[1].dims,n=r.length,a=z.normalizeAxis(t.axis,n),s=r.slice(0);s.splice(a,1,...i);let o=r[a],u=e[0].dataType===9?4:1,d=Math.ceil(z.size(s)/u),h=[{type:12,data:d},{type:6,data:o},{type:12,data:a},...ee(e[0].dims,e[1].dims,s)],p=f=>{let g=N("data",e[0].dataType,e[0].dims.length,u),y=N("inputIndices",e[1].dataType,e[1].dims.length),b=X("output",e[0].dataType,s.length,u),E=w=>{let k=i.length,T=`var indicesIndices${w}  = ${y.type.indices}(0);`;for(let I=0;I<k;I++)T+=`${k>1?`indicesIndices${w}[${I}]`:`indicesIndices${w}`} = ${s.length>1?`outputIndices${w}[uniforms.axis + ${I}]`:`outputIndices${w}`};`;T+=`
          var idx${w} = ${y.getByIndices(`indicesIndices${w}`)};
          if (idx${w} < 0) {
            idx${w} = idx${w} + uniforms.axisDimLimit;
          }
          var dataIndices${w} : ${g.type.indices};
        `;for(let I=0,A=0;I<n;I++)I===a?(T+=`${n>1?`dataIndices${w}[${I}]`:`dataIndices${w}`} = u32(idx${w});`,A+=k):(T+=`${n>1?`dataIndices${w}[${I}]`:`dataIndices${w}`} = ${s.length>1?`outputIndices${w}[${A}]`:`outputIndices${w}`};`,A++);return T},v;if(e[0].dataType===9){let w=(k,T,I="")=>`
          let outputIndices${T} = ${b.offsetToIndices(`outputOffset + ${T}u`)};
          ${E(T)};
          let offset${T} = ${g.indicesToOffset(`dataIndices${T}`)};
          let index${T} = offset${T} / 4u;
          let component${T} = offset${T} % 4u;
          ${k}[${T}] = ${I}(${g.getByOffset(`index${T}`)}[component${T}]);
        `;v=`
        let outputOffset = global_idx * ${u};
        var value = vec4<u32>(0);
        ${w("value",0,"u32")}
        ${w("value",1,"u32")}
        ${w("value",2,"u32")}
        ${w("value",3,"u32")}
        ${b.setByOffset("global_idx","value")}
      `}else v=`
      let outputIndices = ${b.offsetToIndices("global_idx")};
      ${E("")};
      let value = ${g.getByIndices("dataIndices")};
      ${b.setByOffset("global_idx","value")};
      `;return`
      ${f.registerUniform("outputSize","u32").registerUniform("axisDimLimit","i32").registerUniform("axis","u32").declareVariables(g,y,b)}
      ${f.mainStart()}
        ${f.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}
        ${v}
      }`};return{name:"Gather",shaderCache:{hint:t.cacheKey,inputDependencies:["rank","rank"]},getRunData:()=>({outputs:[{dims:s,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(d/64)},programUniforms:h}),getShaderSource:p}},Ew=e=>Ce({axis:e.axis}),kw=(e,t)=>{let r=e.inputs;yg(r),e.compute(_g(e.inputs,t))}}),wg,Tw,Sw,y6=M(()=>{"use strict";le(),he(),pe(),wg=(e,t,r,i,n,a,s,o,u)=>{let d=[{type:12,data:a},{type:12,data:i},{type:12,data:n},{type:12,data:r},{type:12,data:s},{type:12,data:o},{type:12,data:u}],h=[a];d.push(...ee(t.dims,h));let p=f=>{let g=N("indices_data",t.dataType,t.dims.length),y=X("input_slice_offsets_data",12,1,1),b=[g,y],E=[{name:"output_size",type:"u32"},{name:"batch_dims",type:"u32"},{name:"input_dims",type:"u32",length:n.length},{name:"sizes_from_slice_dims_data",type:"u32",length:r.length},{name:"num_slices_per_batch",type:"u32"},{name:"input_batch_stride",type:"u32"},{name:"num_slice_dims",type:"u32"}];return`
  ${f.registerUniforms(E).declareVariables(...b)}
  ${f.mainStart()}
    ${f.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
    let batch_idx = global_idx / uniforms.num_slices_per_batch;
    let base_offset = batch_idx * uniforms.input_batch_stride;

    let slice_indices_base_offset = global_idx * uniforms.num_slice_dims;
    var relative_slice_offset = 0;
    for (var dim_idx = 0u; dim_idx < uniforms.num_slice_dims; dim_idx ++) {
      var index = i32(indices_data[dim_idx + slice_indices_base_offset].x);
      let input_dim_idx = uniforms.batch_dims + dim_idx;
      if (index < 0) {
        ${n.length===1?"index += i32(uniforms.input_dims);":"index += i32(uniforms.input_dims[input_dim_idx]);"}
      }
      ${r.length===1?"relative_slice_offset += index * i32(uniforms.sizes_from_slice_dims_data);":"relative_slice_offset += index * i32(uniforms.sizes_from_slice_dims_data[dim_idx]);"}
    }

    input_slice_offsets_data[global_idx] =  base_offset + u32(relative_slice_offset);
  }`};return e.compute({name:"computeSliceOffsets",shaderCache:{hint:`${n.length}_${r.length}`,inputDependencies:["rank"]},getRunData:()=>({outputs:[{dims:h,dataType:e.inputs[1].dataType}],dispatchGroup:{x:Math.ceil(a/64)},programUniforms:d}),getShaderSource:p},{inputs:[t],outputs:[-1]})[0]},Tw=(e,t)=>{let r=e.inputs,i=r[0].dims,n=r[0].dataType,a=r[1].dims,s=a[a.length-1],o=z.sizeToDimension(a,a.length-1),u=z.sizeFromDimension(i,t.batchDims+s),d=z.sizeToDimension(i,t.batchDims),h=z.sizeFromDimension(i,t.batchDims),p=o/d,f=new Array(s),g=u;for(let T=0;T<s;++T)f[s-1-T]=g,g*=i[t.batchDims+s-1-T];let y=wg(e,r[1],f,t.batchDims,i,o,p,h,s),b=t.batchDims+s;if(b>i.length)throw new Error("last dimension of indices must not be larger than rank of input tensor");let E=a.slice(0,-1).concat(i.slice(b)),v=z.size(E),w=[{type:12,data:v},{type:12,data:u},...ee(r[0].dims,y.dims,E)],k=T=>{let I=N("data",r[0].dataType,r[0].dims.length),A=N("slice_offsets",12,y.dims.length),O=X("output",r[0].dataType,E.length);return`
          ${T.registerUniform("output_size","u32").registerUniform("slice_size","u32").declareVariables(I,A,O)}
            ${T.mainStart()}
            ${T.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
          let slice_offset = slice_offsets[global_idx / uniforms.slice_size];
          output[global_idx] = data[u32(slice_offset) + global_idx % uniforms.slice_size];
        }`};e.compute({name:"GatherND",shaderCache:{hint:t.cacheKey,inputDependencies:["rank","rank"]},getRunData:()=>({outputs:[{dims:E,dataType:n}],dispatchGroup:{x:Math.ceil(v/64)},programUniforms:w}),getShaderSource:k},{inputs:[r[0],y]})},Sw=e=>({batchDims:e.batch_dims,cacheKey:""})}),vg,bg,Iw,Aw,_6=M(()=>{"use strict";le(),he(),Xe(),pe(),vg=(e,t)=>{if(e.length<3||e.length>4)throw new Error("GatherBlockQuantized requires 3 or 4 inputs.");let r=z.normalizeAxis(t.quantizeAxis,e[0].dims.length),i=t.blockSize,n=e[0],a=e[2],s=e.length===4?e[3]:void 0;if(a.dims.length!==n.dims.length||!n.dims.map((o,u)=>u===r?Math.ceil(o/i)===a.dims[u]:o===a.dims[u]).reduce((o,u)=>o&&u,!0))throw new Error("Scales must have the same rank as the input tensor and the dims should match except on gatherAxis.");if(s){if(s.dataType!==n.dataType)throw new Error("Zero point must have the same data type as the input tensor.");if(s.dims.length!==a.dims.length||!s.dims.map((o,u)=>o===a.dims[u]).reduce((o,u)=>o&&u,!0))throw new Error("Zero point must have the same rank as the input tensor and the dims should match except on quantizeAxis.")}},bg=(e,t)=>{let r=e[0].dims,i=e[1].dims,n=r.length,a=z.normalizeAxis(t.gatherAxis,n),s=z.normalizeAxis(t.quantizeAxis,n),o=r.slice(0);o.splice(a,1,...i);let u=z.size(o),d=e[2].dataType,h=e[0].dataType===22,p=[{type:12,data:u},{type:12,data:s},{type:12,data:a},{type:12,data:t.blockSize},...ee(...e.map((g,y)=>g.dims),o)],f=g=>{let y=N("data",e[0].dataType,e[0].dims.length),b=N("inputIndices",e[1].dataType,e[1].dims.length),E=N("scales",e[2].dataType,e[2].dims.length),v=e.length>3?N("zeroPoint",e[3].dataType,e[3].dims.length):void 0,w=X("output",d,o.length),k=[y,b,E];v&&k.push(v);let T=[{name:"output_size",type:"u32"},{name:"quantize_axis",type:"u32"},{name:"gather_axis",type:"u32"},{name:"block_size",type:"u32"}];return`
        ${g.registerUniforms(T).declareVariables(...k,w)}
        ${g.mainStart()}
        let output_indices = ${w.offsetToIndices("global_idx")};
        var indices_indices = ${b.type.indices}(0);
        ${i.length>1?`
          for (var i: u32 = 0; i < ${i.length}; i++) {
            let index = ${w.indicesGet("output_indices","uniforms.gather_axis + i")};
            ${b.indicesSet("indices_indices","i","index")};
          }`:`indices_indices = ${w.indicesGet("output_indices","uniforms.gather_axis")};`};
        var data_indices = ${y.type.indices}(0);
        for (var i: u32 = 0; i < uniforms.gather_axis; i++) {
          let index = ${w.indicesGet("output_indices","i")};
          ${y.indicesSet("data_indices","i","index")};
        }
        var index_from_indices = ${b.getByIndices("indices_indices")};
        if (index_from_indices < 0) {
          index_from_indices += ${r[a]};
        }
        ${y.indicesSet("data_indices","uniforms.gather_axis","u32(index_from_indices)")};
        for (var i = uniforms.gather_axis + 1; i < ${o.length}; i++) {
          let index = ${w.indicesGet("output_indices",`i + ${i.length} - 1`)};
          ${y.indicesSet("data_indices","i","index")};
        }
        let data_offset = ${y.indicesToOffset("data_indices")};
        let data_index = data_offset % 8;
        // Convert 4-bit packed data to 8-bit packed data.
        let packed_4bit_quantized_data = ${y.getByOffset("data_offset / 8")};
        let packed_8bit_quantized_data = (packed_4bit_quantized_data >> (4 * (data_index % 2))) & 0x0f0f0f0f;
        let quantized_data_vec = ${h?"unpack4xI8":"unpack4xU8"}(u32(packed_8bit_quantized_data));
        let quantized_data = quantized_data_vec[data_index / 2];
        var scale_indices = data_indices;
        let quantize_axis_index = ${E.indicesGet("data_indices","uniforms.quantize_axis")} / uniforms.block_size;
        ${E.indicesSet("scale_indices","uniforms.quantize_axis","quantize_axis_index")};
        var scale = ${E.getByIndices("scale_indices")};
        ${v?`
              let zero_point_indices = scale_indices;
              let zero_point_offset = ${v.indicesToOffset("zero_point_indices")};
              let zero_point_index = zero_point_offset % 8;
              let packed_4bit_zero_points = ${v.getByOffset("zero_point_offset / 8")};
              let packed_8bit_zero_points = (packed_4bit_zero_points >> (4 * (zero_point_index % 2))) & 0x0f0f0f0f;
              let zero_point_vec = ${h?"unpack4xI8":"unpack4xU8"}(u32(packed_8bit_zero_points));
              let zero_point = zero_point_vec[zero_point_index / 2];`:"var zero_point = 0"};
        let dequantized_data = ${pt(d)}(quantized_data - zero_point) * scale;
        ${w.setByOffset("global_idx","dequantized_data")};
    }`};return{name:"GatherBlockQuantized",shaderCache:{hint:`${t.cacheKey};${e.filter((g,y)=>y!==1).map(g=>g.dims.join("_")).join(";")}`,inputDependencies:Array.from({length:e.length},(g,y)=>"rank")},getRunData:()=>({outputs:[{dims:o,dataType:d}],dispatchGroup:{x:Math.ceil(u/64)},programUniforms:p}),getShaderSource:f}},Iw=(e,t)=>{let r=e.inputs;vg(r,t),e.compute(bg(e.inputs,t))},Aw=e=>Ce({blockSize:e.blockSize,gatherAxis:e.gatherAxis,quantizeAxis:e.quantizeAxis})}),$g,xg,Cw,Ow,w6=M(()=>{"use strict";le(),he(),Xe(),pe(),$g=e=>{if(!e||e.length!==2)throw new Error("GatherElements requires 2 inputs.");if(e[0].dims.length<1)throw new Error("GatherElements requires that the data input be rank >= 1.");if(e[0].dims.length!==e[1].dims.length)throw new Error(`GatherElements requires that the data input and
                     indices input tensors be of same rank.`)},xg=(e,t)=>{let r=e[0].dims,i=e[0].dataType,n=r.length,a=e[1].dims,s=e[1].dataType,o=z.normalizeAxis(t.axis,n),u=r[o],d=a.slice(0),h=z.size(d),p=N("input",i,n),f=N("indicesInput",s,a.length),g=X("output",i,d.length),y=[{type:12,data:h},{type:6,data:u},{type:12,data:o}];return y.push(...ee(r,a,d)),{name:"GatherElements",shaderCache:{inputDependencies:["rank","rank"]},getRunData:()=>({outputs:[{dims:d,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(h/64)},programUniforms:y}),getShaderSource:b=>`
      ${b.registerUniform("outputSize","u32").registerUniform("axisDimLimit","i32").registerUniform("axis","u32").declareVariables(p,f,g)}
      ${b.mainStart()}
      ${b.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}

      let outputIndices = ${g.offsetToIndices("global_idx")};

      var idx = ${f.getByOffset("global_idx")};
      if (idx < 0) {
        idx = idx + uniforms.axisDimLimit;
      }
      var inputIndices = ${p.type.indices}(outputIndices);
      ${p.indicesSet("inputIndices","uniforms.axis","u32(idx)")};
      let value = ${p.getByIndices("inputIndices")};

      ${g.setByOffset("global_idx","value")};
  }`}},Cw=e=>Ce({axis:e.axis}),Ow=(e,t)=>{let r=e.inputs;$g(r),e.compute(xg(e.inputs,t))}}),Eg,kg,Rw,zw,v6=M(()=>{"use strict";le(),he(),pe(),Eg=e=>{if(!e)throw new Error("Input is missing");if(e.length<2||e.length>3)throw new Error("Invaid input number.");if(e.length===3&&e[2].dims.length>2)throw new Error("Invalid input shape of C");if(e[0].dataType!==e[1].dataType||e.length===3&&e[0].dataType!==e[2].dataType)throw new Error("Input types are mismatched")},kg=(e,t)=>{let r=e[0].dims.slice(),i=e[1].dims.slice(),[n,a,s]=S3.getShapeOfGemmResult(r,t.transA,i,t.transB,e.length===3?e[2].dims:void 0),o=[n,a];if(!o)throw new Error("Can't use gemm on the given tensors");let u=16,d=Math.ceil(a/u),h=Math.ceil(n/u),p=!0,f=z.size(o),g=[{type:12,data:p?d:f},{type:12,data:n},{type:12,data:a},{type:12,data:s},{type:1,data:t.alpha},{type:1,data:t.beta}],y=["type","type"];e.length===3&&(g.push(...ee(e[2].dims)),y.push("rank")),g.push(...ee(o));let b=v=>{let w="";t.transA&&t.transB?w="value += a[k * uniforms.M + m] * b[n * uniforms.K + k];":t.transA&&!t.transB?w="value += a[k * uniforms.M + m] * b[k * uniforms.N + n];":!t.transA&&t.transB?w="value += a[m * uniforms.K + k] * b[n * uniforms.K + k];":!t.transA&&!t.transB&&(w="value += a[m * uniforms.K + k] * b[k * uniforms.N + n];");let k=t.alpha===1?"":"value *= uniforms.alpha;",T=N("a",e[0].dataType,e[0].dims),I=N("b",e[1].dataType,e[1].dims),A=T.type.value,O=null,x=[T,I];e.length===3&&(O=N("c",e[2].dataType,e[2].dims.length),x.push(O));let D=X("output",e[0].dataType,o.length);x.push(D);let V=[{name:"output_size",type:"u32"},{name:"M",type:"u32"},{name:"N",type:"u32"},{name:"K",type:"u32"},{name:"alpha",type:"f32"},{name:"beta",type:"f32"}];return`
  ${v.registerUniforms(V).declareVariables(...x)}

  ${v.mainStart()}
    ${v.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}

    let m = global_idx / uniforms.N;
    let n = global_idx % uniforms.N;

    var value = ${A}(0);
    for (var k: u32 = 0u; k < uniforms.K; k++) {
      ${w}
    }

    ${k}
    ${O!=null?`let cOffset = ${O.broadcastedIndicesToOffset("vec2(m, n)",D)}; value += ${A}(uniforms.beta) * ${O.getByOffset("cOffset")};`:""}
    output[global_idx] = value;
  }`},E=v=>{let w=N("a",e[0].dataType,e[0].dims),k=N("b",e[1].dataType,e[1].dims),T=null,I=[w,k];e.length===3&&(T=N("c",e[2].dataType,e[2].dims.length),I.push(T));let A=X("output",e[0].dataType,o.length);I.push(A);let O=[{name:"num_tile_n",type:"u32"},{name:"M",type:"u32"},{name:"N",type:"u32"},{name:"K",type:"u32"},{name:"alpha",type:"f32"},{name:"beta",type:"f32"}],x="",D="";t.transA&&t.transB?(D=`
      var col = tile_row_start + local_id.x;
      var row = k_start + local_id.y;
      if (col < uniforms.M && row < uniforms.K) {
        tile_a[local_id.y][local_id.x] = a[row * uniforms.M + col];
      } else {
        tile_a[local_id.y][local_id.x] = ${w.type.value}(0);
      }

      col = k_start + local_id.x;
      row = tile_col_start + local_id.y;
      if (col < uniforms.K && row < uniforms.N) {
        tile_b[local_id.y][local_id.x] = b[row * uniforms.K + col];
      } else {
        tile_b[local_id.y][local_id.x] = ${k.type.value}(0);
      }
      `,x="value += tile_a[k][local_id.y] * tile_b[local_id.x][k];"):t.transA&&!t.transB?(D=`
      var col = tile_row_start + local_id.x;
      var row = k_start + local_id.y;
      if (col < uniforms.M && row < uniforms.K) {
        tile_a[local_id.y][local_id.x] = a[row * uniforms.M + col];
      } else {
        tile_a[local_id.y][local_id.x] = ${w.type.value}(0);
      }

      col = tile_col_start + local_id.x;
      row = k_start + local_id.y;
      if (col < uniforms.N && row < uniforms.K) {
        tile_b[local_id.y][local_id.x] = b[row * uniforms.N + col];
      } else {
        tile_b[local_id.y][local_id.x] = ${k.type.value}(0);
      }
      `,x="value += tile_a[k][local_id.y] * tile_b[k][local_id.x];"):!t.transA&&t.transB?(D=`
      var col = k_start + local_id.x;
      var row = tile_row_start + local_id.y;
      if (col < uniforms.K && row < uniforms.M) {
        tile_a[local_id.y][local_id.x] = a[row * uniforms.K + col];
      } else {
        tile_a[local_id.y][local_id.x] = ${w.type.value}(0);
      }

      col = k_start + local_id.x;
      row = tile_col_start + local_id.y;
      if (col < uniforms.K && row < uniforms.N) {
        tile_b[local_id.y][local_id.x] = b[row * uniforms.K + col];
      } else {
        tile_b[local_id.y][local_id.x] = ${k.type.value}(0);
      }
      `,x="value += tile_a[local_id.y][k] * tile_b[local_id.x][k];"):!t.transA&&!t.transB&&(D=`
      var col = k_start + local_id.x;
      var row = tile_row_start + local_id.y;
      if (col < uniforms.K && row < uniforms.M) {
        tile_a[local_id.y][local_id.x] = a[row * uniforms.K + col];
      } else {
        tile_a[local_id.y][local_id.x] = ${w.type.value}(0);
      }

      col = tile_col_start + local_id.x;
      row = k_start + local_id.y;
      if (col < uniforms.N && row < uniforms.K) {
        tile_b[local_id.y][local_id.x] = b[row * uniforms.N + col];
      } else {
        tile_b[local_id.y][local_id.x] = ${k.type.value}(0);
      }
      `,x="value += tile_a[local_id.y][k] * tile_b[k][local_id.x];");let V=t.alpha===1?"":"value *= uniforms.alpha;";return`
  ${v.registerUniforms(O).declareVariables(...I)}
  var<workgroup> tile_a: array<array<${w.type.storage}, ${u}>, ${u}>;
  var<workgroup> tile_b: array<array<${k.type.storage}, ${u}>, ${u}>;
  ${v.mainStart([u,u,1])}
    let tile_col_start = (workgroup_index % uniforms.num_tile_n) * ${u};
    let tile_row_start = (workgroup_index / uniforms.num_tile_n) * ${u};
    let num_tiles = (uniforms.K - 1) / ${u} + 1;
    var k_start = 0u;
    var value = ${A.type.value}(0);
    for (var t: u32 = 0u; t < num_tiles; t++) {
      ${D}
      k_start = k_start + ${u};
      workgroupBarrier();

      for (var k: u32 = 0u; k < ${u}; k++) {
        ${x}
      }
      workgroupBarrier();
    }

    ${V}
    let m = tile_row_start + local_id.y;
    let n = tile_col_start + local_id.x;
    ${T!=null?`let cOffset = ${T.broadcastedIndicesToOffset("vec2(m, n)",A)}; value += ${A.type.value}(uniforms.beta) * ${T.getByOffset("cOffset")};`:""}
    if (m < uniforms.M && n < uniforms.N) {
      output[m * uniforms.N + n] = value;
    }
  }`};return p?{name:"GemmShared",shaderCache:{hint:`${t.cacheKey}`,inputDependencies:y},getRunData:()=>({outputs:[{dims:o,dataType:e[0].dataType}],dispatchGroup:{x:d*h},programUniforms:g}),getShaderSource:E}:{name:"Gemm",shaderCache:{hint:`${t.cacheKey}`,inputDependencies:y},getRunData:()=>({outputs:[{dims:o,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(f/64)},programUniforms:g}),getShaderSource:b}},Rw=e=>{let t=e.transA,r=e.transB,i=e.alpha,n=e.beta;return{transA:t,transB:r,alpha:i,beta:n,cacheKey:`${e.transA};${e.transB};${e.alpha===1}`}},zw=(e,t)=>{Eg(e.inputs),e.compute(kg(e.inputs,t))}}),Or,Yr,Gi,Vi,Tg,Sg,Ig,Ag,Cg,Og,Rg,zg,Bw,Nw,b6=M(()=>{"use strict";le(),he(),Xe(),pe(),[Or,Yr,Gi,Vi]=[0,1,2,3],Tg=e=>{if(e[0].dims.length!==4)throw new Error("only 4-D tensor is supported.");if(e[0].dims.length!==e[1].dims.length)throw new Error("input dimensions must be equal to grid dimensions");if(e[0].dims.length-2!==e[1].dims[e[1].dims.length-1])throw new Error(`last dimension of grid must be equal to ${e[0].dims.length-2}`);if(e[0].dims[0]!==e[1].dims[0])throw new Error("grid batch size must match input batch size")},Sg=`
  fn gs_get_cubic_coeffs(x: f32) -> vec4<f32> {
    let cubic_alpha = -0.75f;
    let x_abs = abs(x);
    var coeffs: vec4<f32>;
    coeffs[0] = (((cubic_alpha * (x_abs + 1) - 5 * cubic_alpha) * (x_abs + 1) + 8 * cubic_alpha) * (x_abs + 1) - 4 * cubic_alpha);
    coeffs[1] = (((cubic_alpha + 2) * x_abs - (cubic_alpha + 3)) * x_abs * x_abs + 1);
    coeffs[2] = (((cubic_alpha + 2) * (1 - x_abs) - (cubic_alpha + 3)) * (1 - x_abs) * (1 - x_abs) + 1);
    coeffs[3] = (((cubic_alpha * (2 - x_abs) - 5 * cubic_alpha) * (2 - x_abs) + 8 * cubic_alpha) * (2 - x_abs) - 4 * cubic_alpha);
    return coeffs;
  }
`,Ig=e=>`
  fn gs_bicubic_interpolate(p: mat4x4<${e}>, x: f32, y: f32) -> ${e} {
    var v: vec4<f32>;
    var coeffs = gs_get_cubic_coeffs(x);
    for (var i = 0; i < 4; i++) {
      v[i] = coeffs[0] * p[i][0] + coeffs[1] * p[i][1] + coeffs[2] * p[i][2] + coeffs[3] * p[i][3];
    }
    coeffs = gs_get_cubic_coeffs(y);
    let pixel = ${e}(coeffs[0] * v[0] + coeffs[1] * v[1] + coeffs[2] * v[2] + coeffs[3] * v[3]);
    return pixel;
  }
`,Ag=e=>`
  fn gs_denormalize(n: f32, length: i32) -> f32 {
    ${e.alignCorners===0?`
    // alignCorners: false => [-1, 1] to [-0.5, length - 0.5]
    return ((n + 1.0) * f32(length) - 1.0) / 2.0;
    `:`
    // alignCorners: true => [-1, 1] to [0, length - 1]
    return (n + 1.0) / 2.0 * (f32(length - 1));
    `}
  }
`,Cg=e=>`
  ${e.paddingMode==="reflection"?`
      fn gs_reflect(x: i32, x_min: f32, x_max: f32) -> u32 {
        var dx = 0.0;
        var fx = f32(x);
        let range = x_max - x_min;
        if (fx < x_min) {
          dx = x_min - fx;
          let n = u32(dx / range);
          let r = dx - f32(n) * range;
          if (n % 2 == 0) {
            fx = x_min + r;
          } else {
            fx = x_max - r;
          }
        } else if (fx > x_max) {
          dx = fx - x_max;
          let n = u32(dx / range);
          let r = dx - f32(n) * range;
          if (n % 2 == 0) {
            fx = x_max - r;
          } else {
            fx = x_min + r;
          }
        }
        return u32(fx);
      }`:""}
`,Og=(e,t,r)=>`
  fn pixel_at_grid(r: i32, c: i32, H: i32, W: i32, batch: u32, channel: u32, border: vec4<f32>) -> ${t} {
     var pixel = ${t}(0);
     var indices = vec4<u32>(0);
     indices[${Or}] = batch;
     indices[${Yr}] = channel;`+(()=>{switch(r.paddingMode){case"zeros":return`
          if (r >= 0 && r < H && c >=0 && c < W) {
            indices[${Gi}] = u32(r);
            indices[${Vi}] = u32(c);
          } else {
            return ${t}(0);
          }
        `;case"border":return`
          indices[${Gi}] = u32(clamp(r, 0, H - 1));
          indices[${Vi}] = u32(clamp(c, 0, W - 1));
        `;case"reflection":return`
          indices[${Gi}] = gs_reflect(r, border[1], border[3]);
          indices[${Vi}] = gs_reflect(c, border[0], border[2]);
        `;default:throw new Error(`padding mode ${r.paddingMode} is not supported`)}})()+`
    return ${e.getByIndices("indices")};
  }
`,Rg=(e,t,r)=>(()=>{switch(r.mode){case"nearest":return`
          let result = pixel_at_grid(i32(round(y)), i32(round(x)), H_in, W_in, indices[${Or}], indices[${Yr}], border);
        `;case"bilinear":return`
          let x1 = i32(floor(x));
          let y1 = i32(floor(y));
          let x2 = x1 + 1;
          let y2 = y1 + 1;

          let p11 = pixel_at_grid(y1, x1, H_in, W_in, indices[${Or}], indices[${Yr}], border);
          let p12 = pixel_at_grid(y1, x2, H_in, W_in, indices[${Or}], indices[${Yr}], border);
          let p21 = pixel_at_grid(y2, x1, H_in, W_in, indices[${Or}], indices[${Yr}], border);
          let p22 = pixel_at_grid(y2, x2, H_in, W_in, indices[${Or}], indices[${Yr}], border);

          let dx2 = ${t}(f32(x2) - x);
          let dx1 = ${t}(x - f32(x1));
          let dy2 = ${t}(f32(y2) - y);
          let dy1 = ${t}(y - f32(y1));
          let result = dy2 * (dx2 * p11 + dx1 * p12) + dy1 * (dx2 * p21 + dx1 * p22);
        `;case"bicubic":return`
          let x0 = i32(floor(x)) - 1;
          let y0 = i32(floor(y)) - 1;
          var p: mat4x4<${t}>;
          for (var h = 0; h < 4; h++) {
            for (var w = 0; w < 4; w++) {
              p[h][w] = pixel_at_grid(h + y0, w + x0, H_in, W_in, indices[${Or}], indices[${Yr}], border);
            }
          }

          let dx = x - f32(x0 + 1);
          let dy = y - f32(y0 + 1);
          let result = gs_bicubic_interpolate(p, dx, dy);
        `;default:throw new Error(`mode ${r.mode} is not supported`)}})()+`${e.setByOffset("global_idx","result")}`,zg=(e,t)=>{let r=N("x",e[0].dataType,e[0].dims.length),i=[e[1].dims[0],e[1].dims[1],e[1].dims[2]],n=N("grid",e[1].dataType,i.length,2),a=[e[0].dims[0],e[0].dims[1],e[1].dims[1],e[1].dims[2]];t.format==="NHWC"&&(a=[e[0].dims[0],e[1].dims[1],e[1].dims[2],e[0].dims[3]],[Or,Yr,Gi,Vi]=[0,3,1,2]);let s=X("output",e[0].dataType,a.length),o=r.type.value,u=z.size(a),d=[{type:12,data:u},...ee(e[0].dims,i,a)],h=p=>`
  ${p.registerUniform("output_size","u32").declareVariables(r,n,s)}
  ${Sg}
  ${Ig(o)}
  ${Ag(t)}
  ${Cg(t)}
  ${Og(r,o,t)}

  ${p.mainStart()}
    ${p.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
      let H_in = i32(uniforms.x_shape[${Gi}]);
      let W_in = i32(uniforms.x_shape[${Vi}]);

      ${t.alignCorners===0?`
      let x_min = -0.5;
      let x_max = f32(W_in) - 0.5;
      let y_min = -0.5;
      let y_max = f32(H_in) - 0.5;
      `:`
      let x_min = 0.0;
      let x_max = f32(W_in) - 1.0;
      let y_min = 0.0;
      let y_max = f32(H_in) - 1.0;
      `};
      let border = vec4<f32>(x_min, y_min, x_max, y_max);

      let indices = ${s.offsetToIndices("global_idx")};
      var grid_indices = vec3<u32>(indices[${Or}], indices[${Gi}], indices[${Vi}]);
      let nxy = ${n.getByIndices("grid_indices")};
      var x = gs_denormalize(f32(nxy[0]), W_in);
      var y = gs_denormalize(f32(nxy[1]), H_in);

      ${Rg(s,o,t)}
  }`;return{name:"GridSample",shaderCache:{hint:`${t.cacheKey}`,inputDependencies:["type","type"]},getRunData:p=>{let f=z.size(a);return{outputs:[{dims:a,dataType:p[0].dataType}],dispatchGroup:{x:Math.ceil(f/64)},programUniforms:d}},getShaderSource:h}},Bw=(e,t)=>{Tg(e.inputs),e.compute(zg(e.inputs,t))},Nw=e=>Ce({alignCorners:e.align_corners,mode:e.mode,paddingMode:e.padding_mode,format:e.format})}),Tt,Bg,Mw,vd,Ng,Oa,Dw,Lw=M(()=>{"use strict";le(),he(),Xe(),fc(),yc(),pe(),_i(),Tt=(e,t)=>e.length>t&&e[t].dims.length>0?e[t]:void 0,Bg=(e,t)=>{let r=e[0],i=Tt(e,1),n=Tt(e,2),a=Tt(e,3),s=Tt(e,4),o=Tt(e,5),u=Tt(e,6),d=Tt(e,7);if(r.dims.length!==3&&r.dims.length!==5)throw new Error("Input query is expected to have 3 or 5 dimensions");let h=r.dims[0],p=r.dims[1],f=r.dims.length===3?r.dims[2]:t.numHeads*r.dims[4],g=p,y=0,b=0,E=Math.floor(f/t.numHeads);if(u&&d&&z.size(u.dims)&&z.size(d.dims)){if(u.dims.length!==4)throw new Error('Input "past_key" is expected to have 4 dimensions');if(u.dims[0]!==h||u.dims[1]!==t.numHeads||u.dims[3]!==E)throw new Error('Input "past_key" shape (batch_size, num_heads, past_sequence_length, head_size)');if(d.dims[0]!==h||d.dims[1]!==t.numHeads||d.dims[3]!==E)throw new Error('Input "past_value" shape (batch_size, num_heads, past_sequence_length, head_size)');if(u.dims[2]!==d.dims[2])throw new Error('Input "past_key" and "past_value" shall have same dim 2 (past_sequence_length)');if(d.dims.length!==4)throw new Error('Input "past_value" is expected to have 4 dimensions');y=u.dims[2],b=u.dims[2]}else if(u&&z.size(u.dims)||d&&z.size(d.dims))throw new Error('Input "past_key" and "past_value" shall be both present or both absent');let v;if(i&&z.size(i.dims)>0){if(r.dims.length!==3)throw new Error('Input "query" is expected to have 3 dimensions when key is given');if(i.dims.length<3||i.dims.length>5)throw new Error('Input "key" is expected to have 3, 4, or 5 dimensions');if(r.dims[0]!==i.dims[0])throw new Error('Input "query" and "key" shall have same dim 0 (batch size)');if(i.dims.length===3){if(i.dims[2]!==r.dims[2])throw new Error('Input "query" and "key" shall have same dim 2 (hidden_size)');v=2,g=i.dims[1]}else if(i.dims.length===5){if(i.dims[2]!==t.numHeads||i.dims[3]!==2||i.dims[4]!==E)throw new Error('Expect "key" shape (batch_size, kv_sequence_length, num_heads, 2, head_size) for packed kv');if(n)throw new Error('Expect "value" be none when "key" has packed kv format.');v=5,g=i.dims[1]}else{if(i.dims[1]!==t.numHeads||i.dims[3]!==E)throw new Error('Expect "key" shape (batch_size, num_heads, kv_sequence_length, head_size) for past_key');v=0,g=i.dims[2]}}else{if(r.dims.length!==5)throw new Error('Input "query" is expected to have 5 dimensions when key is empty');if(r.dims[2]!==t.numHeads||r.dims[3]!==3)throw new Error('Expect "query" shape (batch_size, kv_sequence_length, num_heads, 3, head_size) for packed kv');v=3}if(a&&z.size(a.dims)>0){if(a.dims.length!==1)throw new Error('Input "bias" is expected to have 1 dimension');if(i&&i.dims.length===5&&i.dims[3]===2)throw new Error("bias is not allowed for packed kv.")}let w=y+g,k=0;if(s&&z.size(s.dims)>0){k=8;let O=s.dims;throw O.length===1?O[0]===h?k=1:O[0]===3*h+2&&(k=3):O.length===2&&O[0]===h&&O[1]===w&&(k=5),k===8?new Error('Input "key_padding_mask" shape shall be (batch_size) or (batch_size, total_sequence_length)'):new Error("Mask not supported")}let T=!1,I=f;if(n&&z.size(n.dims)>0){if(n.dims.length!==3&&n.dims.length!==4)throw new Error('Input "value" is expected to have 3 or 4 dimensions');if(r.dims[0]!==n.dims[0])throw new Error('Input "query" and "value" shall have same dim 0 (batch_size)');if(n.dims.length===3){if(g!==n.dims[1])throw new Error('Input "key" and "value" shall have the same dim 1 (kv_sequence_length)');I=n.dims[2]}else{if(g!==n.dims[2])throw new Error('Input "key" and "value" shall have the same dim 2 (kv_sequence_length)');I=n.dims[1]*n.dims[3],T=!0}}let A=!1;if(s&&z.size(s.dims)>0)throw new Error("Key padding mask is not supported");if(o&&z.size(o.dims)>0){if(o.dims.length!==4)throw new Error('Input "attention_bias" is expected to have 4 dimensions');if(o.dims[0]!==h||o.dims[1]!==t.numHeads||o.dims[2]!==p||o.dims[3]!==w)throw new Error('Expect "attention_bias" shape (batch_size, num_heads, sequence_length, total_sequence_length)')}return{batchSize:h,sequenceLength:p,pastSequenceLength:y,kvSequenceLength:g,totalSequenceLength:w,maxSequenceLength:b,inputHiddenSize:0,hiddenSize:f,vHiddenSize:I,headSize:E,vHeadSize:Math.floor(I/t.numHeads),numHeads:t.numHeads,isUnidirectional:!1,pastPresentShareBuffer:!1,maskFilterValue:t.maskFilterValue,maskType:k,scale:t.scale,broadcastResPosBias:A,passPastInKv:T,qkvFormat:v}},Mw=e=>Ce({...e}),vd=Ce({perm:[0,2,1,3]}),Ng=(e,t,r,i,n,a,s)=>{let o=[i,n,a],u=z.size(o),d=[{type:12,data:u},{type:12,data:s},{type:12,data:a}],h=p=>{let f=X("qkv_with_bias",t.dataType,o),g=N("qkv",t.dataType,o),y=N("bias",r.dataType,o),b=[{name:"output_size",type:"u32"},{name:"bias_offset",type:"u32"},{name:"hidden_size",type:"u32"}];return`
  ${p.registerUniforms(b).declareVariables(g,y,f)}
  ${p.mainStart()}
    ${p.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
    let bias_offset_idx = (global_idx % uniforms.hidden_size) + uniforms.bias_offset;

    qkv_with_bias[global_idx] = qkv[global_idx] + bias[bias_offset_idx];
  }`};return e.compute({name:"MultiHeadAttentionAddBias",shaderCache:{inputDependencies:["type","type"]},getRunData:()=>({outputs:[{dims:o,dataType:t.dataType,gpuDataType:0}],dispatchGroup:{x:Math.ceil(u/64)},programUniforms:d}),getShaderSource:h},{inputs:[t,r],outputs:[-1]})[0]},Oa=(e,t,r,i,n,a,s,o)=>{let u=a;if(s&&z.size(s.dims)>0){if(i===1)throw new Error("AddBiasReshape is not implemented. Please export your model with packed QKV or KV");return u=Ng(e,a,s,t,i,r*n,o),u=u.reshape([t,i,r,n]),r===1||i===1?u:e.compute(Gt(u,vd.perm),{inputs:[u],outputs:[-1]})[0]}else return a.dims.length===3&&(u=a.reshape([t,i,r,n])),r===1||i===1?u:e.compute(Gt(u,vd.perm),{inputs:[u],outputs:[-1]})[0]},Dw=(e,t)=>{let r=Bg(e.inputs,t),i=e.inputs[0],n=Tt(e.inputs,1),a=Tt(e.inputs,2),s=Tt(e.inputs,3),o=Tt(e.inputs,4),u=Tt(e.inputs,5),d=Tt(e.inputs,6),h=Tt(e.inputs,7);if(i.dims.length===5)throw new Error("Packed QKV is not implemented");if(n?.dims.length===5)throw new Error("Packed KV is not implemented");let p=n&&a&&n.dims.length===4&&a.dims.length===4,f=Oa(e,r.batchSize,r.numHeads,r.sequenceLength,r.headSize,i,s,0);if(p)return Ba(e,f,n,a,o,void 0,d,h,u,r);if(!n||!a)throw new Error("key and value must be provided");let g=Oa(e,r.batchSize,r.numHeads,r.kvSequenceLength,r.headSize,n,s,r.hiddenSize),y=Oa(e,r.batchSize,r.numHeads,r.kvSequenceLength,r.vHeadSize,a,s,2*r.hiddenSize);Ba(e,f,g,y,o,void 0,d,h,u,r)}}),Mg,Dg,Lg,Pg,Zd,Pw,Uw,Fw=M(()=>{"use strict";le(),he(),Xe(),pe(),Mg=e=>{if(!e||e.length<1)throw new Error("too few inputs")},Dg=(e,t)=>{let r=[],i=t.numOutputs;return e[1].dims[0]>0&&(e[1].getBigInt64Array().forEach(n=>r.push(Number(n))),i=r.length),Ce({numOutputs:i,axis:t.axis,splitSizes:r})},Lg=e=>`
fn calculateOutputIndex(index: u32) -> u32 {
    for (var i: u32 = 0u; i < ${e}u; i += 1u ) {
    if (index < ${Z("uniforms.size_in_split_axis","i",e)}) {
        return i;
    }
    }
    return ${e}u;
}`,Pg=e=>{let t=e.length,r=[];for(let i=0;i<t;++i){let n=e[i].setByIndices("indices","input[global_idx]");t===1?r.push(n):i===0?r.push(`if (output_number == ${i}u) { ${n} }`):i===t-1?r.push(`else { ${n} }`):r.push(`else if (output_number == ${i}) { ${n} }`)}return`
      fn writeBufferData(output_number: u32, indices: ${e[0].type.indices}, global_idx: u32) {
        ${r.join(`
`)}
      }`},Zd=(e,t)=>{let r=e[0].dims,i=z.size(r),n=e[0].dataType,a=z.normalizeAxis(t.axis,r.length),s=new Array(t.numOutputs),o=N("input",n,r.length),u=new Array(t.numOutputs),d=[],h=[],p=0,f=[{type:12,data:i}];for(let y=0;y<t.numOutputs;y++){p+=t.splitSizes[y],u[y]=p;let b=r.slice();b[a]=t.splitSizes[y],h.push(b),s[y]=X(`output${y}`,n,b.length),d.push({dims:h[y],dataType:e[0].dataType})}f.push({type:12,data:u},...ee(r,...h));let g=y=>`
  ${y.registerUniform("input_size","u32").registerUniform("size_in_split_axis","u32",u.length).declareVariables(o,...s)}
  ${Lg(u.length)}
  ${Pg(s)}

  ${y.mainStart()}
    ${y.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.input_size")}

    var indices = ${o.offsetToIndices("global_idx")};
    var index = ${o.indicesGet("indices",a)};
    let output_number = calculateOutputIndex(index);
    if (output_number != 0) {
      index -= ${Z("uniforms.size_in_split_axis","output_number - 1u",u.length)};
      ${o.indicesSet("indices",a,"index")};
    }
    writeBufferData(output_number, indices, global_idx);
  }`;return{name:"Split",shaderCache:{hint:t.cacheKey,inputDependencies:["rank"]},getShaderSource:g,getRunData:()=>({outputs:d,dispatchGroup:{x:Math.ceil(i/64)},programUniforms:f})}},Pw=(e,t)=>{Mg(e.inputs);let r=e.inputs.length===1?t:Dg(e.inputs,t);e.compute(Zd(e.inputs,r),{inputs:[0]})},Uw=e=>{let t=e.axis,r=e.splitSizes,i=e.numOutputs<0?r.length:e.numOutputs;if(i!==r.length)throw new Error("numOutputs and splitSizes length must be equal");return Ce({axis:t,numOutputs:i,splitSizes:r})}}),Ug,wo,Gw,Vw=M(()=>{"use strict";le(),he(),Xe(),pe(),Ug=(e,t)=>{let[r,i,n,a]=e,{numHeads:s,rotaryEmbeddingDim:o}=t;if(r.dims.length!==3&&r.dims.length!==4)throw new Error(`Input 'x' is expected to have 3 or 4 dimensions, got ${r.dims.length}`);if(!z.areEqual(i.dims,[])&&!z.areEqual(i.dims,[1])&&i.dims.length!==2)throw new Error(`Input 'position_ids' is expected to have 0, 1, or 2 dimensions, got ${i.dims.length}`);if(n.dims.length!==2)throw new Error(`Input 'cos_cache' is expected to have 2 dimensions, got ${n.dims.length}`);if(a.dims.length!==2)throw new Error(`Input 'sin_cache' is expected to have 2 dimensions, got ${a.dims.length}`);if(!z.areEqual(n.dims,a.dims))throw new Error("Inputs 'cos_cache' and 'sin_cache' are expected to have the same shape");if(o>0&&s===0)throw new Error("num_heads must be provided if rotary_embedding_dim is specified");let u=r.dims[0],d=r.dims[r.dims.length-2],h=n.dims[0],p=z.sizeFromDimension(r.dims,1)/d,f=o===0?n.dims[1]*2:p/s;if(o>f)throw new Error("rotary_embedding_dim must be less than or equal to head_size");if(i.dims.length===2){if(u!==i.dims[0])throw new Error(`Input 'position_ids' dimension 0 should be of size batch_size, got ${i.dims[0]}`);if(d!==i.dims[1])throw new Error(`Input 'position_ids' dimension 1 should be of size sequence_length, got ${i.dims[1]}`)}if(d>h)throw new Error("Updating cos_cache and sin_cache in RotaryEmbedding is not currently supported");if(f/2!==n.dims[1]&&o/2!==n.dims[1])throw new Error(`Input 'cos_cache' dimension 1 should be same as head_size / 2 or rotary_embedding_dim / 2, got ${n.dims[1]}`)},wo=(e,t)=>{let{interleaved:r,numHeads:i,rotaryEmbeddingDim:n,scale:a}=t,s=e[0].dims[0],o=z.sizeFromDimension(e[0].dims,1),u=e[0].dims[e[0].dims.length-2],d=o/u,h=e[2].dims[1],p=n===0?h*2:d/i,f=new Array(s,u,d/p,p-h),g=z.computeStrides(f),y=[{type:1,data:a},{type:12,data:f},{type:12,data:g},...e[0].dims.length===3?new Array({type:12,data:[o,d,p,1]}):[],...e[0].dims.length===4?new Array({type:12,data:[o,p,u*p,1]}):[],...ee(e[0].dims,e[1].dims,e[2].dims,e[3].dims,e[0].dims)],b=E=>{let v=N("input",e[0].dataType,e[0].dims.length),w=N("position_ids",e[1].dataType,e[1].dims.length),k=N("cos_cache",e[2].dataType,e[2].dims.length),T=N("sin_cache",e[3].dataType,e[3].dims.length),I=X("output",e[0].dataType,e[0].dims.length);return E.registerUniforms([{name:"scale",type:"f32"},{name:"global_shape",type:"u32",length:f.length},{name:"global_strides",type:"u32",length:g.length},{name:"input_output_strides",type:"u32",length:g.length}]),`
        ${E.declareVariables(v,w,k,T,I)}

        ${E.mainStart(Ln)}
          let half_rotary_emb_dim = uniforms.${k.name}_shape[1];
          let bsnh = global_idx / uniforms.global_strides % uniforms.global_shape;
          let size = uniforms.global_shape[0] * uniforms.global_strides[0];
          ${E.guardAgainstOutOfBoundsWorkgroupSizes("size")}

          if (bsnh[3] < half_rotary_emb_dim) {
            let position_ids_idx =
                ${w.broadcastedIndicesToOffset("bsnh.xy",X("",w.type.tensor,2))};
            let position_id =
                u32(${w.getByOffset("position_ids_idx")}) + select(0, bsnh[1], position_ids_idx == 0);
            let i = dot(bsnh, uniforms.input_output_strides) + select(0, bsnh[3], ${r});
            let j = i + select(half_rotary_emb_dim, 1, ${r});
            let re = ${v.getByOffset("i")} * ${k.get("position_id","bsnh[3]")} -
                ${v.getByOffset("j")} * ${T.get("position_id","bsnh[3]")};
            ${I.setByOffset("i","re")}
            let im = ${v.getByOffset("i")} * ${T.get("position_id","bsnh[3]")} +
                ${v.getByOffset("j")} * ${k.get("position_id","bsnh[3]")};
            ${I.setByOffset("j","im")}
          } else {
            let k = dot(bsnh, uniforms.input_output_strides) + half_rotary_emb_dim;
            ${I.setByOffset("k",v.getByOffset("k"))}
          }
        }`};return{name:"RotaryEmbedding",shaderCache:{hint:Ce({interleaved:r}).cacheKey,inputDependencies:["rank","rank","rank","rank"]},getShaderSource:b,getRunData:()=>({outputs:[{dims:e[0].dims,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(z.size(f)/Ln)},programUniforms:y})}},Gw=(e,t)=>{Ug(e.inputs,t),e.compute(wo(e.inputs,t))}}),Fg,Gg,bd,Vg,Ww,$6=M(()=>{"use strict";Xe(),le(),yc(),Lw(),Fw(),_i(),Vw(),pe(),Fg=(e,t)=>{if(t.doRotary&&e.length<=7)throw new Error("cos_cache and sin_cache inputs are required if do_rotary is specified");let r=e[0],i=e[1],n=e[2],a=e[3],s=e[4];if(t.doRotary!==0&&e.length<=7)throw new Error("cos_cast and sin_cache are expected if do_rotary attribute is non-zero");if(t.localWindowSize!==-1)throw new Error("Local attention is not supported");if(t.softcap!==0)throw new Error("Softcap is not supported");if(t.rotaryInterleaved!==0)throw new Error("Rotary interleaved is not supported");if(t.smoothSoftmax)throw new Error("Smooth softmax is not supported");if(r.dims.length!==3&&r.dims.length!==5)throw new Error("Input query is expected to have 3 or 5 dimensions");let o=!1,u=r.dims[0],d=r.dims[1],h=r.dims.length===3?o?r.dims[2]/3:r.dims[2]:t.numHeads*r.dims[4],p=d,f=0,g=!i||i.dims.length===0,y=Math.floor(g?h/(t.numHeads+2*t.kvNumHeads):h/t.numHeads);g&&(h=y*t.numHeads);let b=a&&a.dims.length!==0,E=s&&s.dims.length!==0;if(b&&a.dims.length===4&&a.dims[0]===u&&a.dims[1]!==t.kvNumHeads&&a.dims[2]===t.kvNumHeads&&a.dims[3]===y)throw new Error("BSNH pastKey/pastValue is not supported");if(b&&E){if(a.dims.length!==4)throw new Error('Input "past_key" is expected to have 4 dimensions');if(s.dims.length!==4)throw new Error('Input "past_value" is expected to have 4 dimensions');f=a.dims[2]}else if(b||E)throw new Error('Input "past_key" and "past_value" shall be both present or both absent');let v=1;if(i&&i.dims.length>0){if(r.dims.length!==3)throw new Error('Input "query" is expected to have 3 dimensions when key is given');if(i.dims.length<3||i.dims.length>5)throw new Error('Input "key" is expected to have 3, 4, or 5 dimensions');if(r.dims[0]!==i.dims[0])throw new Error('Input "query" and "key" shall have same dim 0 (batch size)');if(i.dims.length===3){if(r.dims[2]%i.dims[2]!==0)throw new Error('Dimension 2 of "query" should be a multiple of "key"');p=i.dims[1]}else if(i.dims.length===5){if(i.dims[2]!==t.numHeads||i.dims[3]!==2||i.dims[4]!==y)throw new Error('Expect "key" shape (batch_size, kv_sequence_length, num_heads, 2, head_size) for packed kv');if(n)throw new Error('Expect "value" be none when "key" has packed kv format.');p=i.dims[1]}else{if(i.dims[1]!==t.numHeads||i.dims[3]!==y)throw new Error('Expect "key" shape (batch_size, num_heads, kv_sequence_length, head_size) for past_key');p=i.dims[2]}}else{if(r.dims.length!==3&&r.dims.length!==5)throw new Error('Input "query" is expected to have 3 or 5 dimensions when key is empty');if(r.dims.length===5&&(r.dims[2]!==t.numHeads||r.dims[3]!==3))throw new Error('Expect "query" shape (batch_size, kv_sequence_length, num_heads, 3, head_size) for packed kv');v=3}let w=0,k=!1,T=t.kvNumHeads?y*t.kvNumHeads:h;if(n&&n.dims.length>0){if(n.dims.length!==3&&n.dims.length!==4)throw new Error('Input "value" is expected to have 3 or 4 dimensions');if(r.dims[0]!==n.dims[0])throw new Error('Input "query" and "value" shall have same dim 0 (batch_size)');if(n.dims.length===3){if(p!==n.dims[1])throw new Error('Input "key" and "value" shall have the same dim 1 (kv_sequence_length)');T=n.dims[2]}else{if(p!==n.dims[2])throw new Error('Input "past_key" and "past_value" shall have the same dim 2 (kv_sequence_length)');T=n.dims[1]*n.dims[3],k=!0}}let I=e.length>4?e[5]:void 0;if(I){if(I.dims.length===0)throw new Error("seqlens_k must be at least 1D, got scalar.");let A=I.dims.reduce((O,x)=>O*x,1);if(A!==u)throw new Error(`seqlens_k must have batch_size (${u}) elements, got ${A}.`);for(let O=0;O<I.dims.length;O++)if(I.dims[O]!==1&&I.dims[O]!==u)throw new Error(`seqlens_k has unexpected shape. Each dimension must be 1 or batch_size (${u}), got dims[${O}] = ${I.dims[O]}.`)}return{batchSize:u,sequenceLength:d,pastSequenceLength:f,kvSequenceLength:p,totalSequenceLength:-1,maxSequenceLength:-1,inputHiddenSize:0,hiddenSize:h,vHiddenSize:T,headSize:y,vHeadSize:Math.floor(T/t.kvNumHeads),numHeads:t.numHeads,kvNumHeads:t.kvNumHeads,nReps:t.numHeads/t.kvNumHeads,pastPresentShareBuffer:!1,maskType:w,scale:t.scale,broadcastResPosBias:!1,passPastInKv:k,qkvFormat:v}},Gg=Ce({perm:[0,2,1,3]}),bd=(e,t,r)=>{let i=t,n=r.kvNumHeads;return t.dims.length===3&&r.kvSequenceLength!==0&&(i=t.reshape([r.batchSize,r.kvSequenceLength,n,r.headSize]),i=e.compute(Gt(i,Gg.perm),{inputs:[i],outputs:[-1]})[0]),i},Vg=(e,t,r,i)=>{let n=7,a=["type","type"],s=[e*t],o=e*t,u=[{type:12,data:o},{type:12,data:t},{type:12,data:e}],d=h=>{let p=N("seq_lens",r.dataType,r.dims),f=N("total_seq_lens",i.dataType,i.dims),g=X("pos_ids",n,s),y=[{name:"output_size",type:"u32"},{name:"sequence_length",type:"u32"},{name:"batch_size",type:"u32"}];return`
  ${h.registerUniforms(y).declareVariables(p,f,g)}
  ${h.mainStart()}
    ${h.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
    let total_sequence_length = u32(${f.getByOffset("0")});
    let is_subsequent_prompt = uniforms.sequence_length > 1 && uniforms.sequence_length != total_sequence_length;
    let is_first_prompt = !is_subsequent_prompt && uniforms.sequence_length == total_sequence_length;
    let batch_idx = global_idx / uniforms.sequence_length;
    let sequence_idx = i32(global_idx % uniforms.sequence_length);
    var pos_id: i32 = 0;
    let seqlen = ${p.getByOffset("batch_idx")};
    let total_seqlen = seqlen + 1;
    if (is_first_prompt) {
      if (sequence_idx < total_seqlen) {
        pos_id = sequence_idx;
      } else {
        pos_id = 1;
      }
      ${g.setByOffset("global_idx","pos_id")}
    } else if (is_subsequent_prompt) {
      let past_seqlen = total_seqlen - i32(uniforms.sequence_length);
      if (past_seqlen + sequence_idx < total_seqlen) {
        pos_id = past_seqlen + sequence_idx;
      } else {
        pos_id = 1;
      }
      ${g.setByOffset("global_idx","pos_id")}
    } else if (global_idx < uniforms.batch_size) {
      ${g.setByOffset("global_idx","seqlen")}
    };
  }
  `};return{name:"GeneratePositionIds",shaderCache:{hint:`${e};${t}`,inputDependencies:a},getRunData:()=>({outputs:[{dims:s,dataType:n}],dispatchGroup:{x:Math.ceil(o/64)},programUniforms:u}),getShaderSource:d}},Ww=(e,t)=>{if(e.inputs.length>14&&e.inputs[14]||e.inputs.length>15&&e.inputs[15])throw new Error("GroupQueryAttention (JSEP): q_norm_weight / k_norm_weight inputs are not supported. The per-head Q/K RMS normalization prologue is implemented only on the CUDA and native WebGPU EPs.");let r=Fg(e.inputs,t);if(e.inputs[0].dims.length===5)throw new Error("Packed QKV is not implemented");if(e.inputs[1]?.dims.length===5)throw new Error("Packed KV is not implemented");let i=e.inputs[0],n=e.inputs[1]&&e.inputs[1].dims.length>0?e.inputs[1]:void 0,a=e.inputs[2]&&e.inputs[2].dims.length>0?e.inputs[2]:void 0,s=e.inputs[3]&&e.inputs[3].dims.length!==0?e.inputs[3]:void 0,o=e.inputs[4]&&e.inputs[4].dims.length!==0?e.inputs[4]:void 0,u=e.inputs.length>4?e.inputs[5]:void 0,d=e.inputs.length>5?e.inputs[6]:void 0,h=r.kvNumHeads?r.kvNumHeads:r.numHeads,p=Ce({axis:2,numOutputs:3,splitSizes:[r.numHeads*r.headSize,h*r.headSize,h*r.headSize]}),[f,g,y]=!n&&!a?e.compute(Zd([i],p),{inputs:[i],outputs:[-1,-1,-1]}):[i,n,a],b,E;if(t.doRotary){let T=e.compute(Vg(r.batchSize,r.sequenceLength,u,d),{inputs:[u,d],outputs:[-1]})[0],I=e.inputs[7],A=e.inputs[8],O=Ce({interleaved:t.rotaryInterleaved!==0,numHeads:r.numHeads,rotaryEmbeddingDim:0,scale:t.scale}),x=[f,T,I,A],D=[-1];b=e.compute(wo(x,O),{inputs:x,outputs:D})[0],x.splice(0,1,g);let V=Ce({interleaved:t.rotaryInterleaved!==0,numHeads:r.kvNumHeads,rotaryEmbeddingDim:0,scale:t.scale});E=e.compute(wo(x,V),{inputs:x,outputs:D})[0]}let v=Oa(e,r.batchSize,r.numHeads,r.sequenceLength,r.headSize,t.doRotary?b:f,void 0,0),w=bd(e,t.doRotary?E:g,r),k=bd(e,y,r);Ba(e,v,w,k,void 0,void 0,s,o,void 0,r,u,d)}}),$d,Wg,qg,qw,x6=M(()=>{"use strict";le(),he(),_i(),pe(),$d=(e,t,r,i,n,a,s,o)=>{let u=Ke(a),d=u===1?"f32":`vec${u}f`,h=u===1?"vec2f":`mat2x${u}f`,p=n*s,f=64;p===1&&(f=256);let g=[n,s,a/u],y=[n,s,2],b=["rank","type","type"],E=[];E.push(...ee(g,y));let v=w=>{let k=N("x",t.dataType,3,u),T=N("scale",r.dataType,r.dims),I=N("bias",i.dataType,i.dims),A=X("output",1,3,2),O=[k,T,I,A];return`
  var<workgroup> workgroup_shared : array<${h}, ${f}>;
  const workgroup_size = ${f}u;
  ${w.declareVariables(...O)}
  ${w.mainStart(f)}
    let batch = workgroup_index / uniforms.x_shape[1];
    let channel = workgroup_index % uniforms.x_shape[1];
    let hight = uniforms.x_shape[2];
    // initialize workgroup memory
    var sum = ${d}(0);
    var squared_sum = ${d}(0);
    for (var h = local_idx; h < hight; h += workgroup_size) {
      let value = ${d}(${k.get("batch","channel","h")});
      sum += value;
      squared_sum += value * value;
    }
    workgroup_shared[local_idx] = ${h}(sum, squared_sum);
    workgroupBarrier();

    for (var currSize = workgroup_size >> 1;  currSize > 0; currSize = currSize >> 1) {
      if (local_idx < currSize) {
        workgroup_shared[local_idx] = workgroup_shared[local_idx] + workgroup_shared[local_idx + currSize];
      }
      workgroupBarrier();
    }
    if (local_idx == 0) {
      let sum_final = ${yi("workgroup_shared[0][0]",u)} / f32(hight * ${u});
      let squared_sum_final = ${yi("workgroup_shared[0][1]",u)} / f32(hight * ${u});

      let inv_std_dev = inverseSqrt(squared_sum_final - sum_final * sum_final + f32(${o}));
      let channel_scale = inv_std_dev * f32(scale[channel]);
      let channel_shift = f32(bias[channel]) - sum_final * channel_scale;
      output[workgroup_index] = vec2f(channel_scale, channel_shift);
    }
  }`};return e.compute({name:"InstanceNormComputeChannelScaleShift",shaderCache:{hint:`${u};${o};${f}`,inputDependencies:b},getRunData:()=>({outputs:[{dims:y,dataType:1}],dispatchGroup:{x:p},programUniforms:E}),getShaderSource:v},{inputs:[t,r,i],outputs:[-1]})[0]},Wg=(e,t,r)=>{let i=t[0].dims,n=i,a=2,s=i[0],o=i[1],u=z.sizeFromDimension(i,a),d=Ke(u),h=z.size(n)/d,p=$d(e,t[0],t[1],t[2],s,u,o,r.epsilon),f=[s,o,u/d],g=[s,o],y=["type","none"],b=E=>{let v=N("x",t[0].dataType,f.length,d),w=N("scale_shift",1,g.length,2),k=X("output",t[0].dataType,f.length,d),T=[v,w,k];return`
  ${E.registerUniform("output_size","u32").declareVariables(...T)}
  ${E.mainStart()}
  ${E.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
      let outputIndices = ${k.offsetToIndices("global_idx")};
      let batch = outputIndices[0];
      let channel = outputIndices[1];
      let scale_shift = ${w.getByIndices("vec2<u32>(batch, channel)")};
      let value = ${v.getByOffset("global_idx")} * ${k.type.value}(scale_shift.x) + ${k.type.value}(scale_shift.y);
      ${k.setByOffset("global_idx","value")};
  }`};e.compute({name:"InstanceNormalization",shaderCache:{hint:`${d}`,inputDependencies:y},getRunData:()=>({outputs:[{dims:n,dataType:t[0].dataType}],dispatchGroup:{x:Math.ceil(h/64)},programUniforms:[{type:12,data:h},...ee(f,g,f)]}),getShaderSource:b},{inputs:[t[0],p]})},qg=(e,t,r)=>{let i=t[0].dims,n=i,a=i[0],s=i[i.length-1],o=z.sizeFromDimension(i,1)/s,u=Ke(s),d=z.size(n)/u,h=[{type:12,data:o},{type:12,data:Math.floor(s/u)}],p=["type","type"],f=!1,g=[0,i.length-1];for(let v=0;v<i.length-2;v++)f=f||i[v+1]!==1,g.push(v+1);f=f&&i[i.length-1]!==1;let y=f?e.compute(Gt(e.inputs[0],g),{inputs:[e.inputs[0]],outputs:[-1]})[0]:e.inputs[0].reshape(Array.from({length:i.length},(v,w)=>i[g[w]])),b=$d(e,y,t[1],t[2],a,o,s,r.epsilon),E=v=>{let w=ft(t[0].dataType),k=u===1?"vec2f":`mat${u}x2f`,T=O=>{let x=O===0?"x":"y",D=u===1?"f32":`vec${u}f`;switch(u){case 1:return`${w}(${D}(scale.${x}))`;case 2:return`vec2<${w}>(${D}(scale[0].${x}, scale[1].${x}))`;case 4:return`vec4<${w}>(${D}(scale[0].${x}, scale[1].${x}, scale[2].${x}, scale[3].${x}))`;default:throw new Error(`Not supported compoents ${u}`)}},I=N("input",t[0].dataType,t[0].dims,u),A=X("output",t[0].dataType,n,u);return`
  @group(0) @binding(0) var<storage, read> input : array<${I.type.storage}>;
  @group(0) @binding(1) var<storage, read> scale_input : array<${k}>;
  @group(0) @binding(2) var<storage, read_write> output : array<${A.type.storage}>;
  struct Uniforms {H: u32, C : u32};
  @group(0) @binding(3) var<uniform> uniforms: Uniforms;

  ${v.mainStart()}
    let current_image_number = global_idx / (uniforms.C * uniforms.H);
    let current_channel_number = global_idx % uniforms.C;

    let scale_offset = current_image_number * uniforms.C + current_channel_number;
    let scale = scale_input[scale_offset];
    output[global_idx] = fma(input[global_idx], ${T(0)}, ${T(1)});
  }`};e.compute({name:"InstanceNormalizationNHWC",shaderCache:{hint:`${u}`,inputDependencies:p},getRunData:()=>({outputs:[{dims:n,dataType:t[0].dataType}],dispatchGroup:{x:Math.ceil(d/64)},programUniforms:h}),getShaderSource:E},{inputs:[t[0],b]})},qw=(e,t)=>{t.format==="NHWC"?qg(e,e.inputs,t):Wg(e,e.inputs,t)}}),jg,Hg,jw,E6=M(()=>{"use strict";le(),he(),pe(),jg=e=>{if(!e||e.length<2)throw new Error("layerNorm requires at least 2 inputs.")},Hg=(e,t,r)=>{let i=t.simplified,n=e[0].dims,a=e[1],s=!i&&e[2],o=n,u=z.normalizeAxis(t.axis,n.length),d=z.sizeToDimension(n,u),h=z.sizeFromDimension(n,u),p=z.size(a.dims),f=s?z.size(s.dims):0;if(p!==h||s&&f!==h)throw new Error(`Size of X.shape()[axis:] == ${h}.
       Size of scale and bias (if provided) must match this.
       Got scale size of ${p} and bias size of ${f}`);let g=[];for(let I=0;I<n.length;++I)I<u?g.push(n[I]):g.push(1);let y=Ke(h),b=["type","type"],E=[{type:12,data:d},{type:1,data:h},{type:12,data:Math.floor(h/y)},{type:1,data:t.epsilon}];s&&b.push("type");let v=r>1,w=r>2,k=I=>{let A=ft(e[0].dataType),O=[N("x",e[0].dataType,e[0].dims,y),N("scale",a.dataType,a.dims,y)];s&&O.push(N("bias",s.dataType,s.dims,y)),O.push(X("output",e[0].dataType,o,y)),v&&O.push(X("mean_data_output",1,g)),w&&O.push(X("inv_std_output",1,g));let x=[{name:"norm_count",type:"u32"},{name:"norm_size",type:"f32"},{name:"norm_size_vectorized",type:"u32"},{name:"epsilon",type:"f32"}];return`
  ${I.registerUniforms(x).declareVariables(...O)}
  ${I.mainStart()}
    ${I.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.norm_count")}
    let offset = global_idx * uniforms.norm_size_vectorized;
    var mean_vector = ${Gd("f32",y)};
    var mean_square_vector = ${Gd("f32",y)};

    for (var h: u32 = 0u; h < uniforms.norm_size_vectorized; h++) {
      let value = ${Mn(A,y,"x[h + offset]")};
      mean_vector += value;
      mean_square_vector += value * value;
    }
    let mean = ${yi("mean_vector",y)} / uniforms.norm_size;
    let inv_std_dev = inverseSqrt(${yi("mean_square_vector",y)} / uniforms.norm_size ${i?"":"- mean * mean"} + uniforms.epsilon);

    for (var j: u32 = 0; j < uniforms.norm_size_vectorized; j++) {
      let f32input = ${Mn(A,y,"x[j + offset]")};
      let f32scale = ${Mn(A,y,"scale[j]")};
      output[j + offset] = ${O[0].type.value}((f32input ${i?"":"- mean"}) * inv_std_dev * f32scale
        ${s?`+ ${Mn(A,y,"bias[j]")}`:""}
      );
    }

    ${v?"mean_data_output[global_idx] = mean":""};
    ${w?"inv_std_output[global_idx] = inv_std_dev":""};
  }`},T=[{dims:o,dataType:e[0].dataType}];return v&&T.push({dims:g,dataType:1}),w&&T.push({dims:g,dataType:1}),{name:"LayerNormalization",shaderCache:{hint:`${y};${r};${i}`,inputDependencies:b},getRunData:()=>({outputs:T,dispatchGroup:{x:Math.ceil(d/64)},programUniforms:E}),getShaderSource:k}},jw=(e,t)=>{jg(e.inputs),e.compute(Hg(e.inputs,t,e.outputCount))}}),Kg,Hw,k6=M(()=>{"use strict";he(),$c(),xc(),Kg=e=>{if(!e||e.length!==2)throw new Error("MatMul requires 2 inputs.");if(e[0].dims[e[0].dims.length-1]!==e[1].dims[e[1].dims.length-2])throw new Error("shared dimension does not match.")},Hw=e=>{Kg(e.inputs);let t=Dn.calcShape(e.inputs[0].dims,e.inputs[1].dims,!0);if(!t)throw new Error("Can't use matmul on the given tensors");let r=t[t.length-1],i=e.inputs[0].dims[e.inputs[0].dims.length-1];if(r<8&&i<8)e.compute(bc(e.inputs,{activation:""},t));else{let n=t[t.length-2],a=z.size(e.inputs[0].dims.slice(0,-2)),s=z.size(e.inputs[1].dims.slice(0,-2));if(a!==1&&n===1&&s===1){let o=e.inputs[0].reshape([1,a,i]),u=e.inputs[1].reshape([1,i,r]),d=[1,a,r],h=[o,u];e.compute(_o(h,{activation:""},t,d),{inputs:h})}else e.compute(_o(e.inputs,{activation:""},t))}}}),Xg,Yg,Zg,Kw,Xw,T6=M(()=>{"use strict";le(),he(),Xe(),pe(),Xg=(e,t)=>{if(e.length<3||e.length>4)throw new Error("MatMulNBits requires 3 or 4 inputs");let r=e[0],i=r.dims.length;if(r.dims[i-1]!==t.k)throw new Error("The last dim of input shape does not match the k value");let n=Math.floor((t.k+t.blockSize-1)/t.blockSize),a=t.blockSize/8*t.bits,s=e[1];if(!z.areEqual(s.dims,[t.n,n,a]))throw new Error("The second inputs must be 3D tensor with shape N X nBlocksPerCol X blobSize");let o=e[2].dims;if(z.size(o)!==t.n*n)throw new Error("scales input size error.");if(e.length===4){let u=e[3].dims,d=t.n*(t.bits===8?n:Math.floor((n*t.bits+7)/8));if(z.size(u)!==d)throw new Error("zeroPoints input size error.")}},Yg=(e,t)=>{let r=e[0].dims,i=r.length,n=r[i-2],a=t.k,s=t.n,o=r.slice(0,i-2),u=z.size(o),d=e[1].dims[2]/4,h=e[0].dataType,p=Ke(t.k),f=Ke(d),g=Ke(s),y=o.concat([n,s]),b=n>1&&s/g%2===0?2:1,E=z.size(y)/g/b,v=64,w=[],k=[u,n,a/p],T=z.convertShape(e[1].dims).slice();T.splice(-1,1,d/f),w.push(...ee(k)),w.push(...ee(T)),w.push(...ee(e[2].dims)),e.length===4&&w.push(...ee(z.convertShape(e[3].dims)));let I=[u,n,s/g];w.push(...ee(I));let A=O=>{let x=k.length,D=N("a",e[0].dataType,x,p),V=N("b",12,T.length,f),te=N("scales",e[2].dataType,e[2].dims.length),Y=[D,V,te],ie=e.length===4?N("zero_points",12,e[3].dims.length):void 0;ie&&Y.push(ie);let ne=I.length,R=X("output",e[0].dataType,ne,g),F=ft(e[0].dataType),P=(()=>{switch(p){case 1:return`array<${F}, 8>`;case 2:return`mat4x2<${F}>`;case 4:return`mat2x4<${F}>`;default:throw new Error(`${p}-component is not supported.`)}})(),we=Math.floor(32/t.bits),oe=Math.floor(we/8),ce=()=>{let j="";for(let K=0;K<oe;K++){let Pe=K*t.bits*4,tr=Pe+t.bits;j+=`
          // reuse a data (pass ${K})
            var input_offset${K>0?K:""} = ${K===0?D.indicesToOffset(`${D.type.indices}(batch, row, word_offset)`):"input_offset"};
            var a_data${K>0?K:""}: ${P};
            for (var j${K>0?K:""}: u32 = 0; j${K>0?K:""} < ${8/p}; j${K>0?K:""}++) {
              a_data${K>0?K:""}[j${K>0?K:""}] = ${D.getByOffset(`input_offset${K>0?K:""}`)};
              input_offset${K>0?K:""}++;
            }
          `;for(let yt=0;yt<g*b;yt++)j+=`
            b_value = ${f===1?`b${yt}_data`:`b${yt}_data[i]`};
            ${t.bits===2?`{
              let half_word = b_value >> ${K*16}u;
              let byte_lo = half_word & 0xFFu;
              let byte_hi = (half_word >> 8u) & 0xFFu;
              let spread_word = (byte_lo & 0xFu) | ((byte_lo >> 4u) << 8u) | ((byte_hi & 0xFu) << 16u) | ((byte_hi >> 4u) << 24u);
              b_value_lower = unpack4xU8(spread_word & b_mask);
              b_value_upper = unpack4xU8((spread_word >> 2u) & b_mask);
            }`:`b_value_lower = unpack4xU8((b_value >> ${Pe}u) & b_mask);
            b_value_upper = unpack4xU8((b_value >> ${tr}u) & b_mask);`}
            b_quantized_values = ${P}(${Array.from({length:4},(tt,rt)=>`${F}(b_value_lower[${rt}]), ${F}(b_value_upper[${rt}])`).join(", ")});
            b_dequantized_values = ${p===1?`${P}(${Array.from({length:8},(tt,rt)=>`(b_quantized_values[${rt}] - ${ie?`zero_point${yt}`:"zero_point"}) * scale${yt}`).join(", ")});`:`(b_quantized_values - ${P}(${Array(8).fill(`${ie?`zero_point${yt}`:"zero_point"}`).join(",")})) * scale${yt};`};
            workgroup_shared[local_id.x * ${b} + ${Math.floor(yt/g)}]${g>1?`[${yt%g}]`:""} += ${Array.from({length:8/p},(tt,rt)=>`${p===1?`a_data${K>0?K:""}[${rt}] * b_dequantized_values[${rt}]`:`dot(a_data${K>0?K:""}[${rt}], b_dequantized_values[${rt}])`}`).join(" + ")};
          `}return j},L=()=>{let j=`
            var col_index = col * ${g};
            ${ie?`
            let zero_point_values_per_byte: u32 = ${Math.floor(8/t.bits)}u;
            let zero_point_bytes_per_col = (nBlocksPerCol + zero_point_values_per_byte - 1u) / zero_point_values_per_byte;
            var zero_point_byte_count: u32;
            var zero_point_word_index: u32;
            var zero_point_byte_offset: u32;
            let zero_point_sub_offset: u32 = block % zero_point_values_per_byte;
            var zero_point_bits_offset: u32;
            var zero_point_word: u32;`:`
            // The default zero point is ${Math.pow(2,t.bits-1)} for unsigned ${t.bits}-bit quantization.
            let zero_point = ${F}(${Math.pow(2,t.bits-1).toFixed(1)});`}
            `;for(let K=0;K<g*b;K++)j+=`
            let scale${K} = ${te.getByOffset("col_index * nBlocksPerCol + block")};
            ${ie?`
            zero_point_byte_count = col_index * zero_point_bytes_per_col + (block / zero_point_values_per_byte);
            zero_point_word_index = zero_point_byte_count >> 0x2u;
            zero_point_byte_offset = zero_point_byte_count & 0x3u;
            zero_point_bits_offset = (zero_point_byte_offset << 3) + (zero_point_sub_offset * ${t.bits}u);
            zero_point_word = ${ie.getByOffset("zero_point_word_index")} >> zero_point_bits_offset;
            let zero_point${K} = ${F}((zero_point_word) & ${t.bits===2?"0x3u":"0xFu"});`:""}
            col_index += 1;`;return j},H=()=>{let j=`col_index = col * ${g};`;for(let K=0;K<g*b;K++)j+=`
            let b${K}_data = ${V.getByIndices(`${V.type.indices}(col_index, block, word)`)};
            col_index += 1;`;return j+=`
            var b_value: u32;
            let b_mask: u32 = ${t.bits===2?"0x03030303u":"0x0F0F0F0Fu"};
            var b_value_lower: vec4<u32>;
            var b_value_upper: vec4<u32>;
            var b_quantized_values: ${P};
            var b_dequantized_values: ${P};`,j};return`
        var<workgroup> workgroup_shared: array<${R.type.value}, ${b*v}>;
        ${O.declareVariables(...Y,R)}
        ${O.mainStart([v,1,1])}
          let output_indices = ${R.offsetToIndices(`(global_idx / ${v}) * ${b}`)};
          let col = output_indices[2];
          let row = output_indices[1];
          let batch = output_indices[0];
          let nBlocksPerCol = uniforms.b_shape[1];

          for (var block = local_id.x; block < nBlocksPerCol; block += ${v}) {
            //process one block
            var word_offset: u32 = block * ${t.blockSize/p};
            ${L()}
            for (var word: u32 = 0; word < ${d}; word += ${f}) {
              ${H()}
              for (var i: u32 = 0; i < ${f}; i++) {
                ${ce()}
                word_offset += ${we/p};
              }
            }
          }
          workgroupBarrier();

          if (local_id.x < ${b}) {
            var output_value: ${R.type.value} = ${R.type.value}(0);
            var workgroup_shared_offset: u32 = local_id.x;
            for (var b: u32 = 0u; b < ${v}u; b++) {
              output_value += workgroup_shared[workgroup_shared_offset];
              workgroup_shared_offset += ${b};
            }
            ${R.setByIndices(`${R.type.indices}(batch, row, col + local_id.x)`,"output_value")};
          }
        }`};return{name:"MatMulNBits",shaderCache:{hint:`${t.blockSize};${t.bits};${p};${f};${g};${b};${v}`,inputDependencies:Array(e.length).fill("rank")},getRunData:()=>({outputs:[{dims:y,dataType:h}],dispatchGroup:{x:E},programUniforms:w}),getShaderSource:A}},Zg=(e,t)=>{let r=e[0].dims,i=r.length,n=r[i-2],a=t.k,s=t.n,o=r.slice(0,i-2),u=z.size(o),d=e[1].dims[2]/4,h=e[0].dataType,p=Ke(t.k),f=Ke(d),g=o.concat([n,s]),y=128,b=s%8===0?8:s%4===0?4:1,E=y/b,v=Math.floor(32/t.bits),w=E*f*v,k=w/p,T=w/t.blockSize,I=z.size(g)/b,A=[],O=[u,n,a/p],x=z.convertShape(e[1].dims).slice();x.splice(-1,1,d/f),A.push(...ee(O)),A.push(...ee(x)),A.push(...ee(e[2].dims)),e.length===4&&A.push(...ee(z.convertShape(e[3].dims)));let D=[u,n,s];A.push(...ee(D));let V=te=>{let Y=O.length,ie=N("a",e[0].dataType,Y,p),ne=N("b",12,x.length,f),R=N("scales",e[2].dataType,e[2].dims.length),F=[ie,ne,R],P=e.length===4?N("zero_points",12,e[3].dims.length):void 0;P&&F.push(P);let we=D.length,oe=X("output",e[0].dataType,we),ce=ft(e[0].dataType),L=()=>{switch(p){case 1:return`
          let a_data0 = vec4<${ce}>(sub_a[word_offset], sub_a[word_offset + 1], sub_a[word_offset + 2], sub_a[word_offset + 3]);
          let a_data1 = vec4<${ce}>(sub_a[word_offset + 4], sub_a[word_offset + 5], sub_a[word_offset + 6], sub_a[word_offset + 7]);`;case 2:return`
          let a_data0 = vec4<${ce}>(sub_a[word_offset], sub_a[word_offset + 1]);
          let a_data1 = vec4<${ce}>(sub_a[word_offset + 2], sub_a[word_offset + 3]);`;case 4:return`
          let a_data0 = sub_a[word_offset];
          let a_data1 = sub_a[word_offset + 1];`;default:throw new Error(`${p}-component is not supported.`)}};return`
        var<workgroup> sub_a: array<${ie.type.value}, ${k}>;
        var<workgroup> inter_results: array<array<${oe.type.value}, ${E}>, ${b}>;
        ${te.declareVariables(...F,oe)}
        ${te.mainStart([E,b,1])}
          let output_indices = ${oe.offsetToIndices(`workgroup_index * ${b}`)};
          let col = output_indices[2];
          let row = output_indices[1];
          let batch = output_indices[0];
          let n_blocks_per_col = uniforms.b_shape[1];
          let num_tiles =  (n_blocks_per_col - 1) / ${T} + 1;

          // Loop over shared dimension.
          for (var tile: u32 = 0; tile < num_tiles; tile += 1) {
            let a_col_start = tile * ${k};
            // load one tile A data into shared memory.
            for (var a_offset = local_idx; a_offset < ${k}; a_offset += ${y})
            {
              let a_col = a_col_start + a_offset;
              if (a_col < uniforms.a_shape[2])
              {
                sub_a[a_offset] = ${ie.getByIndices(`${ie.type.indices}(batch, row, a_col)`)};
              } else {
                sub_a[a_offset] = ${ie.type.value}(0);
              }
            }
            workgroupBarrier();

            // each thread process one block
            let b_row = col + local_id.y;
            let block = tile * ${T} + local_id.x;
            ${P?`
            let zero_point_values_per_byte: u32 = ${Math.floor(8/t.bits)}u;
            let zero_point_bytes_per_col = (n_blocks_per_col + zero_point_values_per_byte - 1u) / zero_point_values_per_byte;
            let zero_point_byte_count = b_row * zero_point_bytes_per_col + (block / zero_point_values_per_byte);
            let zero_point_word_index = zero_point_byte_count >> 0x2u;
            let zero_point_byte_offset = zero_point_byte_count & 0x3u;
            let zero_point_sub_offset: u32 = block % zero_point_values_per_byte;
            let zero_point_bits_offset = (zero_point_byte_offset << 3) + (zero_point_sub_offset * ${t.bits}u);
            let zero_point_word = ${P.getByOffset("zero_point_word_index")} >> zero_point_bits_offset;
            let zero_point = ${ce}((zero_point_word) & ${t.bits===2?"0x3u":"0xFu"});`:`
            // The default zero point is ${Math.pow(2,t.bits-1)} for unsigned ${t.bits}-bit quantization.
            let zero_point = ${ce}(${Math.pow(2,t.bits-1).toFixed(1)});`}
            let scale = ${R.getByOffset("b_row * n_blocks_per_col + block")};
            let b_data = ${ne.getByIndices(`${ne.type.indices}(b_row, block, 0)`)};
            var word_offset = local_id.x * ${t.blockSize/p};
            for (var i: u32 = 0; i < ${f}; i++) {
              let b_value = ${f===1?"b_data":"b_data[i]"};
              ${(()=>{let H=Math.floor(v/8),j="";for(let K=0;K<H;K++){let Pe=K*t.bits*4,tr=Pe+t.bits;j+=`
              ${L()}
              {${t.bits===2?`
                let half_word = b_value >> ${K*16}u;
                let byte_lo = half_word & 0xFFu;
                let byte_hi = (half_word >> 8u) & 0xFFu;
                let spread_word = (byte_lo & 0xFu) | ((byte_lo >> 4u) << 8u) | ((byte_hi & 0xFu) << 16u) | ((byte_hi >> 4u) << 24u);
                let b_value_lower = unpack4xU8(spread_word & 0x03030303u);
                let b_value_upper = unpack4xU8((spread_word >> 2u) & 0x03030303u);`:`
                let b_value_lower = unpack4xU8((b_value >> ${Pe}u) & 0x0F0F0F0Fu);
                let b_value_upper = unpack4xU8((b_value >> ${tr}u) & 0x0F0F0F0Fu);`}
                let b_quantized_values = mat2x4<${ce}>(${Array.from({length:4},(yt,tt)=>`${ce}(b_value_lower[${tt}]), ${ce}(b_value_upper[${tt}])`).join(", ")});
                let b_dequantized_values = (b_quantized_values - mat2x4<${ce}>(${Array(8).fill("zero_point").join(",")})) * scale;
                inter_results[local_id.y][local_id.x] += ${Array.from({length:2},(yt,tt)=>`${`dot(a_data${tt}, b_dequantized_values[${tt}])`}`).join(" + ")};
              }
              word_offset += ${8/p};`}return j})()}
            }
            workgroupBarrier();
          }

          if (local_idx < ${b}) {
            var output_value: ${oe.type.value} = ${oe.type.value}(0);
            for (var b = 0u; b < ${E}; b++) {
              output_value += inter_results[local_idx][b];
            }
            if (col + local_idx < uniforms.output_shape[2])
            {
              ${oe.setByIndices(`${oe.type.indices}(batch, row, col + local_idx)`,"output_value")}
            }
          }
        }`};return{name:"BlockwiseMatMulNBits32",shaderCache:{hint:`${t.blockSize};${p};${f};${E};${b}`,inputDependencies:Array(e.length).fill("rank")},getRunData:()=>({outputs:[{dims:g,dataType:h}],dispatchGroup:{x:I},programUniforms:A}),getShaderSource:V}},Kw=(e,t)=>{Xg(e.inputs,t),t.blockSize===32&&e.adapterInfo.isVendor("intel")&&e.adapterInfo.isArchitecture("gen-12lp")?e.compute(Zg(e.inputs,t)):e.compute(Yg(e.inputs,t))},Xw=e=>Ce(e)}),Qg,Jg,ey,ty,ry,iy,ny,ay,Yw,S6=M(()=>{"use strict";le(),he(),pe(),Qg=e=>{if(!e||e.length<1)throw new Error("Too few inputs");if(e[0].dataType!==1&&e[0].dataType!==10)throw new Error("Input type must be float or float16.");if(e.length>=2){let t=e[0].dims.length*2===e[1].dims[0];if(e.length===4&&(t=e[3].dims[0]*2===e[1].dims[0]),!t)throw new Error("The pads should be a 1D tensor of shape [2 * input_rank] or [2 * num_axes].")}},Jg=(e,t,r)=>{let i="";for(let n=t-1;n>=0;--n)i+=`
            k = i32(${e.indicesGet("indices",n)}) - ${Z("uniforms.pads",n,r)};
            if (k < 0) {
              break;
            }
            if (k >= i32(${Z("uniforms.x_shape",n,t)})) {
              break;
            }
            offset += k * i32(${Z("uniforms.x_strides",n,t)});
        `;return`
          value = ${e.type.value}(uniforms.constant_value);
          for (var i = 0; i < 1; i++) {
            var offset = 0;
            var k = 0;
            ${i}
            value = x[offset];
          }
      `},ey=(e,t,r)=>{let i="";for(let n=t-1;n>=0;--n)i+=`
                k = i32(${e.indicesGet("indices",n)}) - ${Z("uniforms.pads",n,r)};
                if (k < 0) {
                  k = -k;
                }
                {
                  let _2n_1 = 2 * (i32(${Z("uniforms.x_shape",n,t)}) - 1);
                  k = k % _2n_1;
                  if(k >= i32(${Z("uniforms.x_shape",n,t)})) {
                    k = _2n_1 - k;
                  }
                }
                offset += k * i32(${Z("uniforms.x_strides",n,t)});
            `;return`
              var offset = 0;
              var k = 0;
              ${i}
              value = x[offset];
          `},ty=(e,t,r)=>{let i="";for(let n=t-1;n>=0;--n)i+=`
                k = i32(${e.indicesGet("indices",n)}) - ${Z("uniforms.pads",n,r)};
                if (k < 0) {
                  k = 0;
                }
                if (k >= i32(${Z("uniforms.x_shape",n,t)})) {
                  k = i32(${Z("uniforms.x_shape",n,t)}) - 1;
                }
                offset += k * i32(${Z("uniforms.x_strides",n,t)});
            `;return`
              var offset = 0;
              var k = 0;
              ${i}
              value = x[offset];
          `},ry=(e,t,r)=>{let i="";for(let n=t-1;n>=0;--n)i+=`
                k = i32(${e.indicesGet("indices",n)}) - ${Z("uniforms.pads",n,r)};
                if (k < 0)  {
                  k += i32(${Z("uniforms.x_shape",n,t)}]);
                }
                if (k >= i32(${Z("uniforms.x_shape",n,t)})) {
                  k -= i32(${Z("uniforms.x_shape",n,t)});
                }
                offset += k * i32(${Z("uniforms.x_strides",n,t)});
            `;return`
              var offset = 0;
              var k = 0;
              ${i}
              value = x[offset];
          `},iy=(e,t,r)=>{switch(r.mode){case 0:return Jg(e,t,r.pads.length);case 1:return ey(e,t,r.pads.length);case 2:return ty(e,t,r.pads.length);case 3:return ry(e,t,r.pads.length);default:throw new Error("Invalid mode")}},ny=(e,t)=>{let r=z.padShape(e[0].dims.slice(),t.pads),i=e[0].dims,n=z.size(r),a=[{type:12,data:n},{type:6,data:t.pads}],s=e.length>=3&&e[2].data;t.mode===0&&a.push({type:s?e[2].dataType:1,data:t.value}),a.push(...ee(e[0].dims,r));let o=["rank"],u=d=>{let h=X("output",e[0].dataType,r.length),p=N("x",e[0].dataType,i.length),f=p.type.value,g=iy(h,i.length,t),y=[{name:"output_size",type:"u32"},{name:"pads",type:"i32",length:t.pads.length}];return t.mode===0&&y.push({name:"constant_value",type:s?f:"f32"}),`
            ${d.registerUniforms(y).declareVariables(p,h)}
            ${d.mainStart()}
            ${d.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}

            let indices = ${h.offsetToIndices("global_idx")};

            var value = ${f}(0);
            ${g}
            output[global_idx] = value;
        }`};return{name:"Pad",shaderCache:{hint:`${t.mode}${s}`,inputDependencies:o},getRunData:()=>({outputs:[{dims:r,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(z.size(r)/64)},programUniforms:a}),getShaderSource:u}},ay=(e,t)=>{if(e.length>1){let r=e[1].getBigInt64Array(),i=e.length>=3&&e[2].data?e[2].dataType===10?e[2].getUint16Array()[0]:e[2].getFloat32Array()[0]:0,n=e[0].dims.length,a=new Int32Array(2*n).fill(0);if(e.length>=4){let o=e[3].getBigInt64Array();for(let u=0;u<o.length;u++)a[Number(o[u])]=Number(r[u]),a[Number(o[u])+n]=Number(r[u+o.length])}else r.forEach((o,u)=>a[Number(u)]=Number(o));let s=[];return a.forEach(o=>s.push(o)),{mode:t.mode,value:i,pads:s}}else return t},Yw=(e,t)=>{Qg(e.inputs);let r=ay(e.inputs,t);e.compute(ny(e.inputs,r),{inputs:[0]})}}),Ea,xd,Ed,kd,Td,sy,oy,Sd,Id,Zw,Qw,Ad,Jw,ev,Cd,tv,rv,iv,nv,I6=M(()=>{"use strict";Vt(),le(),he(),pe(),Ea=e=>{if(Le.webgpu.validateInputContent&&(!e||e.length!==1))throw new Error("Pool ops requires 1 input.")},xd=(e,t,r)=>{let i=t.format==="NHWC",n=e.dims.slice();i&&n.splice(1,0,n.pop());let a=Object.hasOwnProperty.call(t,"dilations"),s=t.kernelShape.slice(),o=t.strides.slice(),u=a?t.dilations.slice():[],d=t.pads.slice();go.adjustPoolAttributes(r,n,s,o,u,d);let h=go.computePoolOutputShape(r,n,o,u,s,d,t.autoPad,t.ceilMode),p=Object.assign({},t);a?Object.assign(p,{kernelShape:s,strides:o,pads:d,dilations:u,cacheKey:t.cacheKey}):Object.assign(p,{kernelShape:s,strides:o,pads:d,cacheKey:t.cacheKey});let f=h.slice();return f.push(f.splice(1,1)[0]),[p,i?f:h]},Ed=(e,t)=>{let r=t.format==="NHWC",i=z.size(e),n=z.size(t.kernelShape),a=[{type:12,data:i},{type:12,data:n}],s=[{name:"outputSize",type:"u32"},{name:"kernelSize",type:"u32"}];if(t.kernelShape.length<=2){let o=t.kernelShape[t.kernelShape.length-1],u=t.strides[t.strides.length-1],d=t.pads[t.pads.length/2-1],h=t.pads[t.pads.length-1],p=!!(d+h);a.push({type:12,data:o},{type:12,data:u},{type:12,data:d},{type:12,data:h}),s.push({name:"kw",type:"u32"},{name:"sw",type:"u32"},{name:"pwStart",type:"u32"},{name:"pwEnd",type:"u32"});let f=!1;if(t.kernelShape.length===2){let g=t.kernelShape[t.kernelShape.length-2],y=t.strides[t.strides.length-2],b=t.pads[t.pads.length/2-2],E=t.pads[t.pads.length-2];f=!!(b+E),a.push({type:12,data:g},{type:12,data:y},{type:12,data:b},{type:12,data:E}),s.push({name:"kh",type:"u32"},{name:"sh",type:"u32"},{name:"phStart",type:"u32"},{name:"phEnd",type:"u32"})}return[a,s,!0,p,f]}else{if(r)throw new Error("Pooling with kernelShape.length > 2 is not supported for NHWC format.");let o=z.computeStrides(t.kernelShape);a.push({type:12,data:o},{type:12,data:t.pads},{type:12,data:t.strides}),s.push({name:"kernelStrides",type:"u32",length:o.length},{name:"pads",type:"u32",length:t.pads.length},{name:"strides",type:"u32",length:t.strides.length});let u=t.pads.reduce((d,h)=>d+h);return[a,s,!!u,!1,!1]}},kd=(e,t,r,i,n,a,s,o,u,d,h,p)=>{let f=n.format==="NHWC",g=t.type.value,y=X("output",t.type.tensor,i);if(n.kernelShape.length<=2){let b="",E="",v="",w=r-(f?2:1);if(h?b=`
                for (var i: u32 = 0u; i < uniforms.kw; i++) {
                  xIndices[${w}] = indices[${w}] * uniforms.sw - uniforms.pwStart + i;
                  if (xIndices[${w}] < 0 || xIndices[${w}]
                      >= uniforms.x_shape[${w}]) {
                    pad++;
                    continue;
                  }
                  let x_val = x[${t.indicesToOffset("xIndices")}];
                  ${a}
                }`:b=`
                for (var i: u32 = 0u; i < uniforms.kw; i++) {
                  xIndices[${w}] = indices[${w}] * uniforms.sw - uniforms.pwStart + i;
                  let x_val = x[${t.indicesToOffset("xIndices")}];
                  ${a}
                }`,n.kernelShape.length===2){let k=r-(f?3:2);p?E=`
                for (var j: u32 = 0u; j < uniforms.kh; j++) {
                  xIndices[${k}] = indices[${k}] * uniforms.sh - uniforms.phStart + j;
                  if (xIndices[${k}] < 0 || xIndices[${k}] >= uniforms.x_shape[${k}]) {
                    pad += i32(uniforms.kw);
                    continue;
                  }
              `:E=`
                for (var j: u32 = 0u; j < uniforms.kh; j++) {
                  xIndices[${k}] = indices[${k}] * uniforms.sh - uniforms.phStart + j;
                `,v=`
              }
            `}return`
            ${e.registerUniforms(u).declareVariables(t,y)}

            ${e.mainStart()}
              ${e.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}

              let indices = ${y.offsetToIndices("global_idx")};
              var xIndices = ${y.offsetToIndices("global_idx")};

              var value = ${g}(${o});
              var pad = 0;
              ${E}
              ${b}
              ${v}
              ${s}

              output[global_idx] = value;
            }`}else{if(f)throw new Error("Pooling with kernelShape.length > 2 is not supported for NHWC format.");let b=n.kernelShape.length,E=n.pads.length,v="";return d?v=`
                if (xIndices[j] >= uniforms.x_shape[j]) {
                  pad++;
                  isPad = true;
                  break;
                }
              }
              if (!isPad) {
                let x_val = x[${t.indicesToOffset("xIndices")}];
                ${a}
              }`:v=`
              }
              let x_val = x[${t.indicesToOffset("xIndices")}];
              ${a}
            `,`
            ${e.registerUniforms(u).declareVariables(t,y)}

            ${e.mainStart()}
              ${e.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}
              let indices = ${y.offsetToIndices("global_idx")};
              var xIndices = ${y.offsetToIndices("global_idx")};

              var offsets: array<u32, ${b}>;

              var value = ${g}(${o});
              var pad = 0;
              var isPad = false;

              for (var i: u32 = 0u; i < uniforms.kernelSize; i++) {
                var offset = i;
                for (var j = 0u; j < ${b-1}u; j++) {
                  offsets[j] = offset / ${Z("uniforms.kernelStrides","j",b)};
                  offset -= offsets[j] * ${Z("uniforms.kernelStrides","j",b)};
                }
                offsets[${b-1}] = offset;

                isPad = false;
                for (var j = ${r-b}u; j < ${r}u; j++) {
                  xIndices[j] = indices[j] * ${Z("uniforms.strides",`j - ${r-b}u`,b)}
                    + offsets[j - ${r-b}u] - ${Z("uniforms.pads","j - 2u",E)};
                  ${v}
              }
              ${s}

              output[global_idx] = value;
            }`}},Td=e=>`${e.format};${e.ceilMode};${e.autoPad};${e.kernelShape.length}`,sy=e=>`${Td(e)};${e.countIncludePad}`,oy=e=>`${Td(e)};${e.storageOrder};${e.dilations}`,Sd=e=>({format:e.format,autoPad:["NOTSET","VALID","SAME_UPPER","SAME_LOWER"][e.auto_pad],ceilMode:e.ceil_mode,kernelShape:e.kernel_shape,strides:e.strides,pads:e.pads}),Id=(e,t,r,i)=>{let[n,a]=xd(t,i,r),s=N("x",t.dataType,t.dims.length),o=s.type.value,u="value += x_val;",d="";n.countIncludePad?d+=`value /= ${o}(uniforms.kernelSize);`:d+=`value /= ${o}(i32(uniforms.kernelSize) - pad);`;let[h,p,f,g,y]=Ed(a,n);h.push(...ee(t.dims,a));let b=["rank"];return{name:e,shaderCache:{hint:`${i.cacheKey};${f};${g};${y}`,inputDependencies:b},getRunData:()=>({outputs:[{dims:a,dataType:t.dataType}],dispatchGroup:{x:Math.ceil(z.size(a)/64)},programUniforms:h}),getShaderSource:E=>kd(E,s,t.dims.length,a.length,n,u,d,0,p,f,g,y)}},Zw=e=>{let t=e.count_include_pad!==0,r=Sd(e);if(r.ceilMode!==0)throw new Error("ceil_mode output-shape is computed, but ceil_mode kernel execution (padding/divisor) is not yet implemented in the WebGPU AveragePool kernel");let i={countIncludePad:t,...r,cacheKey:""};return{...i,cacheKey:sy(i)}},Qw=(e,t)=>{Ea(e.inputs),e.compute(Id("AveragePool",e.inputs[0],!1,t))},Ad={autoPad:"",ceilMode:0,countIncludePad:!1,kernelShape:[],strides:[],pads:[],storageOrder:0,dilations:[]},Jw=e=>{let t=e.format;return{format:t,...Ad,cacheKey:t}},ev=(e,t)=>{Ea(e.inputs),e.compute(Id("GlobalAveragePool",e.inputs[0],!0,t))},Cd=(e,t,r,i)=>{let[n,a]=xd(t,i,r),s=`
      value = max(x_val, value);
    `,o="",u=N("x",t.dataType,t.dims.length),d=["rank"],[h,p,f,g,y]=Ed(a,n);return h.push(...ee(t.dims,a)),{name:e,shaderCache:{hint:`${i.cacheKey};${f};${g};${y}`,inputDependencies:d},getRunData:()=>({outputs:[{dims:a,dataType:t.dataType}],dispatchGroup:{x:Math.ceil(z.size(a)/64)},programUniforms:h}),getShaderSource:b=>kd(b,u,t.dims.length,a.length,n,s,o,t.dataType===10?-65504:-1e5,p,f,g,y)}},tv=(e,t)=>{Ea(e.inputs),e.compute(Cd("MaxPool",e.inputs[0],!1,t))},rv=e=>{let t=e.storage_order,r=e.dilations,i=Sd(e);if(t!==0)throw new Error("column major storage order is not yet supported for MaxPool");if(i.ceilMode!==0)throw new Error("ceil_mode output-shape is computed, but ceil_mode kernel execution (padding) is not yet implemented in the WebGPU MaxPool kernel");let n={storageOrder:t,dilations:r,...i,cacheKey:""};return{...n,cacheKey:oy(n)}},iv=e=>{let t=e.format;return{format:t,...Ad,cacheKey:t}},nv=(e,t)=>{Ea(e.inputs),e.compute(Cd("GlobalMaxPool",e.inputs[0],!0,t))}}),uy,ly,av,sv,A6=M(()=>{"use strict";le(),he(),Xe(),pe(),uy=(e,t)=>{if(e.length<2||e.length>3)throw new Error("DequantizeLinear requires 2 or 3 inputs.");if(e.length===3&&e[1].dims===e[2].dims)throw new Error("x-scale and x-zero-point must have the same shape.");if(e.length===3&&e[0].dataType!==e[2].dataType)throw new Error("x and x-zero-point must have the same data type.");if(e[1].dims.length!==0&&e[1].dims.length!==1&&e[1].dims.length!==e[0].dims.length)throw new Error("scale input must be a scalar, a 1D tensor, or have the same rank as the input tensor.");if(e.length>2){if(e[0].dataType!==e[2].dataType)throw new Error("x and x-zero-point must have the same data type.");if(e[1].dims.length!==e[2].dims.length)throw new Error("scale and zero-point inputs must have the same rank.");if(!e[1].dims.map((r,i)=>r===e[2].dims[i]).reduce((r,i)=>r&&i,!0))throw new Error("scale and zero-point inputs must have the same shape.")}if(t.blockSize>0){if(e[1].dims.length===0||e[1].dims.length===1&&e[1].dims[0]===1)throw new Error("blockSize must be set only for block quantization.");if(!e[1].dims.map((n,a)=>a===t.axis||n===e[0].dims[a]).reduce((n,a)=>n&&a,!0))throw new Error("For block qunatization, scale input shape to match the input shape except for the axis");if(e[1].dims.length!==e[0].dims.length)throw new Error("For block qunatization the scale input rank must be the same as the x rank.");let r=e[0].dims[t.axis],i=e[1].dims[t.axis];if(t.blockSize<Math.ceil(r/i)||t.blockSize>Math.ceil(r/(i-1)-1))throw new Error("blockSize must be with in the range [ceil(dI / Si), ceil(dI / (Si - 1) - 1)].")}},ly=(e,t)=>{let r=z.normalizeAxis(t.axis,e[0].dims.length),i=e[0].dataType,n=i===3,a=e[0].dims,s=e[1].dataType,o=z.size(a),u=i===3||i===2,d=u?[Math.ceil(z.size(e[0].dims)/4)]:e[0].dims,h=e[1].dims,p=e.length>2?e[2]:void 0,f=p?u?[Math.ceil(z.size(p.dims)/4)]:p.dims:void 0,g=h.length===0||h.length===1&&h[0]===1,y=g===!1&&h.length===1,b=Ke(o),E=g&&(!u||b===4),v=E?b:1,w=E&&!u?b:1,k=N("input",u?12:i,d.length,w),T=N("scale",s,h.length),I=p?N("zero_point",u?12:i,f.length):void 0,A=X("output",s,a.length,v),O=[k,T];I&&O.push(I);let x=[d,h];p&&x.push(f);let D=[{type:12,data:o/v},{type:12,data:r},{type:12,data:t.blockSize},...ee(...x,a)],V=te=>{let Y=[{name:"output_size",type:"u32"},{name:"axis",type:"u32"},{name:"block_size",type:"u32"}];return`
      ${te.registerUniforms(Y).declareVariables(...O,A)}
      ${te.mainStart()}
          ${te.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
          let output_indices = ${A.offsetToIndices("global_idx")};

          // Set input x
          ${u?`
            let input = ${k.getByOffset("global_idx / 4")};
            let x_vec = ${n?"unpack4xI8(input)":"unpack4xU8(input)"};
            let x_value = ${v===1?"x_vec[global_idx % 4]":"x_vec"};`:`let x_value = ${k.getByOffset("global_idx")};`};

          // Set scale input
          ${g?`let scale_value= ${T.getByOffset("0")}`:y?`
            let scale_index = ${A.indicesGet("output_indices","uniforms.axis")};
            let scale_value= ${T.getByOffset("scale_index")};`:`
            var scale_indices: ${T.type.indices} = output_indices;
            let index = ${T.indicesGet("scale_indices","uniforms.axis")} / uniforms.block_size;
            ${T.indicesSet("scale_indices","uniforms.axis","index")};
            let scale_value= ${T.getByIndices("scale_indices")};`};

          // Set zero-point input
          ${I?g?u?`
                let zero_point_input = ${I.getByOffset("0")};
                let zero_point_vec =  ${n?"unpack4xI8(zero_point_input)":"unpack4xU8(zero_point_input)"};
                let zero_point_value= zero_point_vec[0]`:`let zero_point_value = ${I.getByOffset("0")}`:y?u?`
                let zero_point_index = ${A.indicesGet("output_indices","uniforms.axis")};
                let zero_point_input = ${I.getByOffset("zero_point_index / 4")};
                let zero_point_vec =  ${n?"unpack4xI8(zero_point_input)":"unpack4xU8(zero_point_input)"};
                let zero_point_value = zero_point_vec[zero_point_index % 4]`:`
                let zero_point_index = ${A.indicesGet("output_indices","uniforms.axis")};
                let zero_point_value = ${I.getByOffset("zero_point_index")};`:u?`
                let zero_point_offset = ${T.indicesToOffset("scale_indices")};
                let zero_point_input = ${I.getByOffset("zero_point_offset / 4")};
                let zero_point_vec = ${n?"unpack4xI8(zero_point_input)":"unpack4xU8(zero_point_input)"};
                let zero_point_value = zero_point_vec[zero_point_offset % 4];`:`let zero_point_value = ${I.getByIndices("scale_indices")};`:`let zero_point_value = ${u?n?"i32":"u32":k.type.value}(0);`};
      // Compute and write output
      ${A.setByOffset("global_idx",`${A.type.value}(x_value - zero_point_value) * scale_value`)};
      }`};return{name:"DequantizeLinear",shaderCache:{hint:t.cacheKey,inputDependencies:I?["rank","rank","rank"]:["rank","rank"]},getShaderSource:V,getRunData:()=>({outputs:[{dims:a,dataType:s}],dispatchGroup:{x:Math.ceil(o/v/64),y:1,z:1},programUniforms:D})}},av=(e,t)=>{uy(e.inputs,t),e.compute(ly(e.inputs,t))},sv=e=>Ce({axis:e.axis,blockSize:e.blockSize})}),dy,cy,ov,C6=M(()=>{"use strict";Vt(),le(),pe(),dy=(e,t,r)=>{let i=e===t,n=e<t&&r<0,a=e>t&&r>0;if(i||n||a)throw new Error("Range these inputs' contents are invalid.")},cy=(e,t,r,i)=>{let n=Math.abs(Math.ceil((t-e)/r)),a=[n],s=n,o=[{type:12,data:s},{type:i,data:e},{type:i,data:r},...ee(a)],u=d=>{let h=X("output",i,a.length),p=h.type.value,f=[{name:"outputSize",type:"u32"},{name:"start",type:p},{name:"delta",type:p}];return`
        ${d.registerUniforms(f).declareVariables(h)}
        ${d.mainStart()}
        ${d.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}
        output[global_idx] = uniforms.start + ${p}(global_idx) * uniforms.delta;
      }`};return{name:"Range",shaderCache:{hint:`${i}`},getShaderSource:u,getRunData:()=>({outputs:[{dims:a,dataType:i}],dispatchGroup:{x:Math.ceil(s/64)},programUniforms:o})}},ov=e=>{let t=0,r=0,i=0;e.inputs[0].dataType===6?(t=e.inputs[0].getInt32Array()[0],r=e.inputs[1].getInt32Array()[0],i=e.inputs[2].getInt32Array()[0]):e.inputs[0].dataType===1&&(t=e.inputs[0].getFloat32Array()[0],r=e.inputs[1].getFloat32Array()[0],i=e.inputs[2].getFloat32Array()[0]),Le.webgpu.validateInputContent&&dy(t,r,i),e.compute(cy(t,r,i,e.inputs[0].dataType),{inputs:[]})}}),hy,py,uv,lv,O6=M(()=>{"use strict";le(),he(),Xe(),pe(),hy=(e,t,r,i)=>{if(e!=="none"&&i!=="i32"&&i!=="u32"&&i!=="f32")throw new Error(`Input ${i} is not supported with reduction ${e}.`);let n=`{
                var oldValue = 0;
                loop {
                  let newValueF32 =`,a=`;
                  let newValue = bitcast<i32>(newValueF32);
                  let res = atomicCompareExchangeWeak(&${t}, oldValue, newValue);
                  if res.exchanged {
                    break;
                  }
                  oldValue = res.old_value;
                }
              }`;switch(e){case"none":return`${t}=${r};`;case"add":return i==="i32"||i==="u32"?`atomicAdd(&${t}, bitcast<${i}>(${r}));`:`
              ${n}bitcast<${i}>(oldValue) + (${r})${a}`;case"max":return i==="i32"||i==="u32"?`atomicMax(&${t}, bitcast<${i}>(${r}));`:`
                ${n}max(bitcast<f32>(oldValue), (${r}))${a}`;case"min":return i==="i32"||i==="u32"?`atomicMin(&${t}, bitcast<${i}>(${r}));`:`${n}min(bitcast<${i}>(oldValue), (${r}))${a}`;case"mul":return`${n}(bitcast<${i}>(oldValue) * (${r}))${a}`;default:throw new Error(`Reduction ${e} is not supported.`)}},py=(e,t)=>{let r=e[0].dims,i=e[1].dims,n=r,a=1,s=Math.ceil(z.sizeToDimension(i,i.length-1)/a),o=i[i.length-1],u=z.sizeFromDimension(r,o),d=[{type:12,data:s},{type:12,data:o},{type:12,data:u},...ee(e[1].dims,e[2].dims,n)],h=p=>{let f=N("indices",e[1].dataType,e[1].dims.length),g=N("updates",e[2].dataType,e[2].dims.length,a),y=t.reduction!=="none"&&t.reduction!==""?B3("output",e[0].dataType,n.length):X("output",e[0].dataType,n.length,a);return`
      ${p.registerUniform("output_size","u32").registerUniform("last_index_dimension","u32").registerUniform("num_updates_elements","u32").declareVariables(f,g,y)}
      ${p.mainStart()}
        ${p.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
  var data_offset = 0u;
  let indices_start = uniforms.last_index_dimension * global_idx;
  let indices_end = indices_start + uniforms.last_index_dimension;
  for (var i = indices_start; i < indices_end; i++) {
    var index = i32(indices[i].x);
    ${e[0].dims.length===1?`
    let element_count_dim = uniforms.output_strides;
    let dim_value = uniforms.output_shape;`:`
    let element_count_dim = uniforms.output_strides[i - indices_start];
    let dim_value = uniforms.output_shape[i - indices_start];`}
    if (index >= 0) {
      if (index >= i32(dim_value)) {
        index = i32(dim_value - 1);
      }
    } else {
      if (index < -i32(dim_value)) {
        index = 0;
      } else {
        index += i32(dim_value);
      }
    }
    data_offset += u32((u32(index) * element_count_dim));
  }

  for (var i = 0u; i < uniforms.num_updates_elements; i++) {
    let value = updates[uniforms.num_updates_elements * global_idx + i];
    ${hy(t.reduction,"output[data_offset + i]","value",y.type.value)}
  }

      }`};return{name:"ScatterND",shaderCache:{hint:`${t.cacheKey}_${t.reduction}`,inputDependencies:["rank","rank"]},getRunData:()=>({outputs:[{dims:n,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(s/64)},programUniforms:d}),getShaderSource:h}},uv=e=>Ce({reduction:e.reduction}),lv=(e,t)=>{e.compute(py(e.inputs,t),{inputs:[e.inputs[1],e.inputs[2]],outputs:[]})}}),fy,my,gy,Od,yy,_y,wy,vy,by,$y,xy,Ey,Rd,ky,Ty,Sy,Iy,Ay,dv,cv,R6=M(()=>{"use strict";le(),he(),Xe(),pe(),fy=(e,t)=>{if(e.every(r=>r>0||(()=>{throw new Error("Resize requires scales input values to be positive")})),e.length>0){if(t.mode==="linear"){if(!(e.length===2||e.length===3||e.length===4&&e[0]===1&&e[1]===1||e.length===4&&e[0]===1&&e[3]===1||e.length===5&&e[0]===1&&e[1]===1))throw new Error(`For linear mode, Resize requires scales to be 2D, 3D, 4D with either two outermost or one innermost and
            one outermost scale values equal to 1, or 5D with two outermost scale values equal to 1`)}else if(t.mode==="cubic"&&!(e.length===2||e.length===4&&e[0]===1&&e[1]===1||e.length===4&&e[0]===1&&e[3]===1))throw new Error("Resize requires scales input size to be 2 or 4 for cubic mode")}},my=(e,t,r)=>{t.every(n=>n>=0&&n<r||(()=>{throw new Error("Resize requires axes input values to be positive and less than rank")}));let i=new Array(r).fill(1);return t.forEach((n,a)=>i[n]=e[a]),i},gy=(e,t,r,i,n,a)=>{let[s,o,u]=r>10?[1,2,3]:[-1,e.length>1?1:-1,-1],d=e[0].dims.length;if(s>0&&e.length>s&&e[s].dims.length>0)e[s].getFloat32Array().forEach(h=>a.push(h));else if(t.coordinateTransformMode==="tf_crop_and_resize")throw new Error("Resize requires RoI input to be specified when coordinateTransformMode is tfCropAndResize");if(o>0&&e.length>o&&e[o].dims.length===1&&e[o].dims[0]>0){if(e[o].getFloat32Array().forEach(h=>i.push(h)),i.length!==0&&i.length!==d&&r>=18&&i.length!==t.axes.length)throw new Error("Resize requires scales input size to be same as input rank or axes size for opset 18 and up");fy(i,t),t.axes.length>0&&my(i,t.axes,d).forEach((h,p)=>i[p]=h)}if(u>0&&e.length>u&&e[u].dims.length===1&&e[u].dims[0]>0&&(e[u].getBigInt64Array().forEach(h=>n.push(Number(h))),n.length!==0&&n.length!==d&&r>=18&&n.length!==t.axes.length))throw new Error("Resize requires sizes input size to be same as input rank or axes size for opset 18 and up");if(t.axes.length>0){if(i.length!==0&&i.length!==t.axes.length)throw new Error('Resize requires "scales" input size to be of axes rank when axes attributes is specified');if(n.length!==0&&n.length!==t.axes.length)throw new Error('Resize requires "sizes" input size to be of rank axes rank when axes attributes is specified')}if(typeof i<"u"&&typeof n<"u"&&i.length>0&&n.length>d)throw new Error("Resize requires only of scales or sizes to be specified")},Od=(e,t,r,i)=>`
  // The whole part and the fractional part are calculated separately due to inaccuracy of floating
  // point division. As an example, f32(21) / f32(7) may evaluate to 2.99... instead of 3, causing an
  // offset-by-one error later in floor().
  let big = (${e}) * (${t});
  let whole = ${i}(big / (${r}));
  let fract = ${i}(big % (${r})) / ${i}(${r});
  return whole + fract;
`,yy=(e,t)=>`fn getOriginalCoordinateFromResizedCoordinate(xResized: u32, xScale: f32, lengthResized: u32,
     lengthOriginal: u32, roiStart: f32, roiEnd: f32) -> ${t} { `+(()=>{switch(e){case"asymmetric":return`
          if (xScale < 1.0 || floor(xScale) != xScale) {
            return ${t}(xResized) / ${t}(xScale);
          } else {
            ${Od("xResized","lengthOriginal","lengthResized",t)}
          }
        `;case"pytorch_half_pixel":return`if (lengthResized > 1) {
                    return (${t}(xResized) + 0.5) / ${t}(xScale) - 0.5;
                  } else {
                    return 0.0;
                  }`;case"tf_half_pixel_for_nn":return`return (${t}(xResized) + 0.5) / ${t}(xScale);`;case"align_corners":return`if (lengthResized == 1) {
                    return 0.0;
                  } else {
                    ${Od("xResized","lengthOriginal - 1","lengthResized - 1",t)}
                  }`;case"tf_crop_and_resize":return`if (lengthResized > 1) {
                    return ${t}(roiStart) * ${t}(lengthOriginal - 1) +
                        (${t}(xResized) * ${t}(roiEnd - roiStart) * ${t}(lengthOriginal - 1)) /
                        ${t}(lengthResized - 1);
                  } else {
                    return 0.5 * ${t}(roiStart + roiEnd) * ${t}(lengthOriginal - 1);
                  }`;case"half_pixel_symmetric":return`const outputWidth = ${t}xScale * ${t}(lengthResized);
                  const adjustment = ${t}(lengthResized) / outputWidth;
                  const center = ${t}(lengthOriginal) / 2;
                  const offset = center * (1 - adjustment);
                  return offset + ((${t}(xResized) + 0.5) / ${t}(xScale)) - 0.5;`;case"half_pixel":return`return ((${t}(xResized) + 0.5) / ${t}(xScale)) - 0.5;`;default:throw new Error(`Coordinate transform mode ${e} is not supported`)}})()+"}",_y=(e,t,r)=>`fn getNearestPixelFromOriginal(xOriginal: ${r}, isDownSample: bool) -> ${r} {`+(()=>{switch(e){case"round_prefer_ceil":return"if (fract(xOriginal) == 0.5) {             return ceil(xOriginal);           } else {             return round(xOriginal);           }";case"floor":return"return floor(xOriginal);";case"ceil":return"return ceil(xOriginal);";case"round_prefer_floor":return"if (fract(xOriginal) == 0.5) {                     return floor(xOriginal);                   } else {                     return round(xOriginal);                   }";default:if(t<11)return"if (isDownSample)                     {                       return ceil(xOriginal);                     } else {                       return xOriginal;                     }";throw new Error(`Nearest mode ${e} is not supported`)}})()+"}",wy=(e,t,r)=>{let i=new Array(r).fill(0).concat(new Array(r).fill(1)),n=e.length===0?i:e.slice();return t.length>0?(t.forEach((a,s)=>{i[a]=n[s],i[s+r]=n[t.length+s]}),i):n},vy=(e,t,r,i)=>{let n=[];if(r.length>0)if(i.length>0){if(e.forEach(a=>n.push(a)),Math.max(...i)>e.length)throw new Error("axes is out of bound");i.forEach((a,s)=>n[a]=r[s])}else r.forEach(a=>n.push(a));else{if(t.length===0)throw new Error("Resize requires either scales or sizes.");n=e.map((a,s)=>Math.round(a*t[s]))}return n},by=(e,t,r)=>{let i=(()=>{switch(r.keepAspectRatioPolicy){case"not_larger":return r.axes.length>0?Math.min(...r.axes.map(a=>t[a]),Number.MAX_VALUE):Math.min(...t,Number.MAX_VALUE);case"not_smaller":return r.axes.length>0?Math.max(...r.axes.map(a=>t[a]),Number.MIN_VALUE):Math.max(...t,Number.MIN_VALUE);default:throw new Error(`Keep aspect ratio policy ${r.keepAspectRatioPolicy} is not supported`)}})();t.fill(1,0,t.length);let n=e.slice();return r.axes.length>0?(r.axes.forEach(a=>t[a]=i),r.axes.forEach(a=>n[a]=Math.round(e[a]*t[a]))):(t.fill(i,0,t.length),n.forEach((a,s)=>n[s]=Math.round(a*t[s]))),n},$y=(e,t,r,i,n)=>`
    fn calculateOriginalIndicesFromOutputIndices(output_indices: ${e.type.indices}) -> array<${e.type.value}, ${r.length}> {
      var original_indices: array<${e.type.value}, ${r.length}>;
      for (var i:u32 = 0; i < ${r.length}; i++) {
        var output_index = ${e.indicesGet("output_indices","i")};
        var scale = ${Z("uniforms.scales","i",i)};
        var roi_low = ${Z("uniforms.roi","i",n)};
        var roi_hi = ${Z("uniforms.roi",`i + ${t.length}`,n)};
        if (scale == 1.0) {
          original_indices[i] = ${e.type.value}(output_index);
        } else {
          var input_shape_i = ${Z("uniforms.input_shape","i",t.length)};
          var output_shape_i = ${Z("uniforms.output_shape","i",r.length)};
          original_indices[i] = getOriginalCoordinateFromResizedCoordinate(output_index, scale, output_shape_i,
                                                                           input_shape_i, roi_low, roi_hi);
        }
      }
      return original_indices;
    }`,xy=(e,t,r,i,n,a,s)=>`
    fn calculateInputIndicesFromOutputIndices(output_indices: ${t.type.indices}) -> ${e.type.indices} {
      var input_indices: ${e.type.indices};
      for (var i:u32 = 0; i < ${i.length}; i++) {
        var output_index = ${t.indicesGet("output_indices","i")};
        var input_index: u32;
        var scale = ${Z("uniforms.scales","i",n)};
        if (scale == 1.0) {
          input_index = output_index;
        } else {
          var roi_low = ${Z("uniforms.roi","i",a)};
          var roi_hi = ${Z("uniforms.roi",`i + ${r.length}`,a)};
          var input_shape_i = ${Z("uniforms.input_shape","i",r.length)};
          var output_shape_i = ${Z("uniforms.output_shape","i",i.length)};
          var original_idx = getOriginalCoordinateFromResizedCoordinate(output_index, scale, output_shape_i,
                                                                        input_shape_i, roi_low, roi_hi);
          if (!${s} || (original_idx >= 0 && original_idx < ${t.type.value}(input_shape_i))) {
            if (original_idx < 0) {
              input_index = 0;
            } else if (original_idx > ${t.type.value}(input_shape_i - 1)) {
              input_index = input_shape_i - 1;
            } else {
              input_index = u32(getNearestPixelFromOriginal(original_idx, scale < 1));
            }
          } else {
            input_index = u32(original_idx);
          }
        }
        ${e.indicesSet("input_indices","i","input_index")}
      }
      return input_indices;
    }`,Ey=(e,t)=>`
    fn checkInputIndices(input_indices: ${e.type.indices}) -> bool {
      for (var i:u32 = 0; i < ${t.length}; i++) {
        var input_index = ${e.indicesGet("input_indices","i")};
        if (input_index < 0 || input_index >= ${Z("uniforms.input_shape","i",t.length)}) {
          return false;
        }
      }
      return true;
    }`,Rd=(e,t,r,i)=>e.rank>i?`
    ${e.indicesSet("input_indices",t,"channel")};
    ${e.indicesSet("input_indices",r,"batch")};
`:"",ky=(e,t,r,i,n)=>{let[a,s,o,u]=r.length===2?[-1,0,1,-1]:[0,2,3,1],d=e.type.value;return`
    fn getInputValue(batch: u32, channel: u32, row: u32, col: u32) -> ${d} {
      var input_indices: ${e.type.indices};
      ${e.indicesSet("input_indices",s,`max(0, min(row, ${r[s]} - 1))`)};
      ${e.indicesSet("input_indices",o,`max(0, min(col, ${r[o]} - 1))`)};
      ${Rd(e,u,a,2)}
      return ${e.getByIndices("input_indices")};
    }

    fn bilinearInterpolation(output_indices: ${t.type.indices}) -> ${d} {
      var originalIndices = calculateOriginalIndicesFromOutputIndices(output_indices);
      var row:${d} = originalIndices[${s}];
      var col:${d} = originalIndices[${o}];
      ${i?`if (row < 0 || row > (${r[s]} - 1) || col < 0 || col > (${r[o]} - 1)) {
        return ${n};
      }`:""};
      row = max(0, min(row, ${r[s]} - 1));
      col = max(0, min(col, ${r[o]} - 1));
      var row1: u32 = u32(row);
      var col1: u32 = u32(col);
      var row2: u32 = u32(row + 1);
      var col2: u32 = u32(col + 1);
      var channel: u32 = ${r.length>2?`u32(originalIndices[${u}])`:"0"};
      var batch: u32 =  ${r.length>2?`u32(originalIndices[${a}])`:"0"};
      var x11: ${d} = getInputValue(batch, channel, row1, col1);
      var x12: ${d} = getInputValue(batch, channel, row1, col2);
      var x21: ${d} = getInputValue(batch, channel, row2, col1);
      var x22: ${d} = getInputValue(batch, channel, row2, col2);
      var dx1: ${d} = abs(row - ${d}(row1));
      var dx2: ${d} = abs(${d}(row2) - row);
      var dy1: ${d} = abs(col - ${d}(col1));
      var dy2: ${d} = abs(${d}(col2) - col);
      if (row1 == row2) {
        dx1 = 0.5;
        dx2 = 0.5;
      }
      if (col1 == col2) {
        dy1 = 0.5;
        dy2 = 0.5;
      }
      return (x11 * dx2 * dy2 + x12 * dx2 * dy1 + x21 * dx1 * dy2 + x22 * dx1 * dy1);
    }`},Ty=(e,t,r,i,n,a,s,o,u,d)=>{let h=r.length===2,p=!0,[f,g]=h?[0,1]:p?[2,3]:[1,2],y=e.type.value,b=E=>{let v=E===f?"row":"col";return`
      fn ${v}CubicInterpolation(input_indices: ${e.type.indices}, output_indices: ${t.type.indices}) -> ${y} {
        var output_index = ${t.indicesGet("output_indices",E)};
        var originalIdx: ${y} = getOriginalCoordinateFromResizedCoordinate(output_index, ${n[E]},
        ${i[E]}, ${r[E]}, ${a[E]}, ${a[E]} + ${r.length});
        var fractOriginalIdx: ${y} = originalIdx - floor(originalIdx);
        var coefs = getCubicInterpolationCoefs(fractOriginalIdx);

        if (${o} && (originalIdx < 0 || originalIdx > (${r[E]} - 1))) {
          return ${u};
        }
        var data: array<${y}, 4> = array<${y}, 4>(0.0, 0.0, 0.0, 0.0);
        for (var i: i32 = -1; i < 3; i++) {
          var ${v}: ${y} = originalIdx + ${y}(i);
          if (${v} < 0 || ${v} >= ${r[E]}) {
            ${d?`coefs[i + 1] = 0.0;
                        continue;`:o?`return ${u};`:`${v} = max(0, min(${v}, ${r[E]} - 1));`};
          }
        var input_indices_copy: ${e.type.indices} = input_indices;
          ${e.indicesSet("input_indices_copy",E,`u32(${v})`)};
          data[i + 1] = ${E===f?e.getByIndices("input_indices_copy"):"rowCubicInterpolation(input_indices_copy, output_indices)"};
        }
        return cubicInterpolation1D(data, coefs);
      }`};return`
    ${b(f)};
    ${b(g)};
  fn getCubicInterpolationCoefs(s: ${y}) -> array<${y}, 4> {
    var absS = abs(s);
    var coeffs: array<${y}, 4> = array<${y}, 4>(0.0, 0.0, 0.0, 0.0);
    var oneMinusAbsS: ${y} = 1.0 - absS;
    var twoMinusAbsS: ${y} = 2.0 - absS;
    var onePlusAbsS: ${y} = 1.0 + absS;
    coeffs[0] = ((${s} * onePlusAbsS - 5 * ${s}) * onePlusAbsS + 8 * ${s}) * onePlusAbsS - 4 * ${s};
    coeffs[1] = ((${s} + 2) * absS - (${s} + 3)) * absS * absS + 1;
    coeffs[2] = ((${s} + 2) * oneMinusAbsS - (${s} + 3)) * oneMinusAbsS * oneMinusAbsS + 1;
    coeffs[3] = ((${s} * twoMinusAbsS - 5 * ${s}) * twoMinusAbsS + 8 * ${s}) * twoMinusAbsS - 4 * ${s};
    return coeffs;
  }

  fn cubicInterpolation1D(x: array<${y}, 4>, coefs: array<${y}, 4>) -> ${y} {
    var coefsSum: ${y} = coefs[0] + coefs[1] + coefs[2] + coefs[3];
    return (x[0] * coefs[0] + x[1] * coefs[1]+ x[2] * coefs[2]+ x[3] * coefs[3]) / coefsSum;
  }

  fn bicubicInterpolation(output_indices: ${t.type.indices}) -> ${y} {
    var input_indices: ${e.type.indices} = output_indices;
    return colCubicInterpolation(input_indices, output_indices);
  }
    `},Sy=(e,t,r,i,n)=>{let[a,s,o,u,d]=r.length===3?[-1,0,1,2,-1]:[0,2,3,4,1],h=e.type.value;return`
    fn getInputValue(batch: u32, channel: u32, depth:u32, height: u32, width: u32) -> ${h} {
      var input_indices: ${e.type.indices};
      ${e.indicesSet("input_indices",s,`max(0, min(depth, ${r[s]} - 1))`)};
      ${e.indicesSet("input_indices",o,`max(0, min(height, ${r[o]} - 1))`)};
      ${e.indicesSet("input_indices",u,`max(0, min(width, ${r[u]} - 1))`)};
      ${Rd(e,d,a,3)}
      return ${e.getByIndices("input_indices")};
    }

    fn trilinearInterpolation(output_indices: ${t.type.indices}) -> ${h} {
      var originalIndices = calculateOriginalIndicesFromOutputIndices(output_indices);
      var depth:${h} = originalIndices[${s}];
      var height:${h} = originalIndices[${o}];
      var width:${h} = originalIndices[${u}];
      ${i?`if (depth < 0 || depth > (${r[s]} - 1) || height < 0 || height > (${r[o]} - 1) || width < 0 || (width > ${r[u]} - 1)) {
      return ${n};
        }`:""};

    depth = max(0, min(depth, ${r[s]} - 1));
      height = max(0, min(height, ${r[o]} - 1));
      width = max(0, min(width, ${r[u]} - 1));
      var depth1: u32 = u32(depth);
      var height1: u32 = u32(height);
      var width1: u32 = u32(width);
      var depth2: u32 = u32(depth + 1);
      var height2: u32 = u32(height + 1);
      var width2: u32 = u32(width + 1);
      var channel: u32 = ${r.length>3?`u32(originalIndices[${d}])`:"0"};
      var batch: u32 =  ${r.length>3?`u32(originalIndices[${a}])`:"0"};

      var x111: ${h} = getInputValue(batch, channel, depth1, height1, width1);
      var x112: ${h} = getInputValue(batch, channel, depth1, height1, width2);
      var x121: ${h} = getInputValue(batch, channel, depth1, height2, width1);
      var x122: ${h} = getInputValue(batch, channel, depth1, height2, width2);
      var x211: ${h} = getInputValue(batch, channel, depth2, height1, width1);
      var x212: ${h} = getInputValue(batch, channel, depth2, height1, width2);
      var x221: ${h} = getInputValue(batch, channel, depth2, height2, width1);
      var x222: ${h} = getInputValue(batch, channel, depth2, height2, width2);
      var dx1: ${h} = abs(depth - ${h}(depth1));
      var dx2: ${h} = abs(${h}(depth2) - depth);
      var dy1: ${h} = abs(height - ${h}(height1));
      var dy2: ${h} = abs(${h}(height2) - height);
      var dz1: ${h} = abs(width - ${h}(width1));
      var dz2: ${h} = abs(${h}(width2) - width);
      if (depth1 == depth2) {
        dx1 = 0.5;
        dx2 = 0.5;
      }
      if (height1 == height2) {
        dy1 = 0.5;
        dy2 = 0.5;
      }
      if (width1 == width2) {
        dz1 = 0.5;
        dz2 = 0.5;
      }
      return (x111 * dx2 * dy2 * dz2 + x112 * dx2 * dy2 * dz1 + x121 * dx2 * dy1 *dz2 + x122 * dx2 * dy1 * dz1 +
              x211 * dx1 * dy2 * dz2 + x212 * dx1 * dy2 * dz1 + x221 * dx1 * dy1 *dz2 + x222 * dx1 * dy1 * dz1);
    }`},Iy=(e,t,r,i,n,a)=>{let s=e.dims,o=wy(a,t.axes,s.length),u=vy(s,i,n,t.axes),d=i.slice();i.length===0&&(d=s.map((w,k)=>w===0?1:u[k]/w),t.keepAspectRatioPolicy!=="stretch"&&(u=by(s,d,t)));let h=X("output",e.dataType,u.length),p=N("input",e.dataType,s.length),f=z.size(u),g=s.length===u.length&&s.every((w,k)=>w===u[k]),y=t.coordinateTransformMode==="tf_crop_and_resize",b=t.extrapolationValue,E=p.type.value,v=w=>`
      ${g?"":`
      ${yy(t.coordinateTransformMode,E)};
      ${(()=>{switch(t.mode){case"nearest":return`
              ${Ey(p,s)};
              ${_y(t.nearestMode,r,E)};
              ${xy(p,h,s,u,d.length,o.length,y)};
              `;case"linear":return`
              ${$y(h,s,u,d.length,o.length)};
              ${(()=>{if(s.length===2||s.length===4)return`${ky(p,h,s,y,b)}`;if(s.length===3||s.length===5)return`${Sy(p,h,s,y,b)}`;throw Error("Linear mode only supports input dims 2, 3, 4 and 5 are supported in linear mode.")})()};
            `;case"cubic":return`
            ${(()=>{if(s.length===2||s.length===4)return`${Ty(p,h,s,u,d,o,t.cubicCoeffA,y,t.extrapolationValue,t.excludeOutside)}`;throw Error("Cubic mode only supports input dims 2 and 4 are supported in linear mode.")})()};
            `;default:throw Error("Invalid resize mode")}})()};
      `}
      ${w.registerUniform("output_size","u32").registerUniform("scales","f32",d.length).registerUniform("roi","f32",o.length).declareVariables(p,h)}
      ${w.mainStart()}
        ${w.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
        ${g?"output[global_idx] = input[global_idx];":`
        let output_indices = ${h.offsetToIndices("global_idx")};
        var input_indices: ${p.type.indices};
        ${(()=>{switch(t.mode){case"nearest":return`input_indices = calculateInputIndicesFromOutputIndices(output_indices);
                if (checkInputIndices(input_indices)) {
                  output[global_idx] = ${p.getByIndices("input_indices")};
                } else {
                  output[global_idx] = ${t.extrapolationValue};
                }`;case"linear":return`output[global_idx] = ${s.length===2||s.length===4?"bilinearInterpolation":"trilinearInterpolation"}(output_indices);`;case"cubic":return"output[global_idx] = bicubicInterpolation(output_indices);";default:throw Error(`Unsupported resize mode: ${t.mode}`)}})()};
`}
      }`;return{name:"Resize",shaderCache:{hint:`${t.cacheKey}|${r}|${d.length>0?t.mode==="cubic"?d:d.length:""}|${n.length>0?n:""}|${o.length>0?o:""}|${g}|${t.mode==="nearest"?s.length:s}`,inputDependencies:["rank"]},getShaderSource:v,getRunData:()=>({outputs:[{dims:u,dataType:e.dataType}],dispatchGroup:{x:Math.ceil(f/64)},programUniforms:[{type:12,data:f},{type:1,data:d},{type:1,data:o},...ee(s,u)]})}},Ay=e=>{let t=e.customDataBuffer;return new Uint32Array(t.buffer,t.byteOffset,1)[0]},dv=(e,t)=>{let r=[],i=[],n=[],a=Ay(e);if(t.antialias!==0)throw Error("Only default value (0) for Antialias attribute is supported");gy(e.inputs,t,a,r,i,n),e.compute(Iy(e.inputs[0],t,a,r,i,n),{inputs:[0]})},cv=e=>{let t=e.antialias,r=e.axes,i=e.coordinateTransformMode,n=e.cubicCoeffA,a=e.excludeOutside!==0,s=e.extrapolationValue,o=e.keepAspectRatioPolicy,u=e.mode,d=e.nearestMode===""?"simple":e.nearestMode;return Ce({antialias:t,axes:r,coordinateTransformMode:i,cubicCoeffA:n,excludeOutside:a,extrapolationValue:s,keepAspectRatioPolicy:o,mode:u,nearestMode:d})}}),Cy,Oy,hv,z6=M(()=>{"use strict";le(),he(),pe(),Cy=e=>{if(!e||e.length<3)throw new Error("layerNorm requires at least 3 inputs.");let t=e[0],r=e[1],i=e[2];if(t.dataType!==r.dataType||t.dataType!==i.dataType)throw new Error("All inputs must have the same data type");if(t.dims.length!==3&&t.dims.length!==2)throw new Error("Input must be 2D or 3D");if(r.dims.length!==3&&r.dims.length!==2)throw new Error("Skip must be 2D or 3D");let n=t.dims[t.dims.length-1],a=t.dims[t.dims.length-2];if(r.dims[r.dims.length-1]!==n)throw new Error("Skip must have the same hidden size as input");if(r.dims[r.dims.length-2]!==a)throw new Error("Skip must have the same sequence length as input");if(i.dims.length!==1)throw new Error("Gamma must be 1D");if(i.dims[i.dims.length-1]!==n)throw new Error("Gamma must have the same hidden size as input");if(e.length>3){let s=e[3];if(s.dims.length!==1)throw new Error("Beta must be 1D");if(s.dims[s.dims.length-1]!==n)throw new Error("Beta must have the same hidden size as input")}if(e.length>4){let s=e[4];if(s.dims.length!==1)throw new Error("Bias must be 1D");if(s.dims[s.dims.length-1]!==n)throw new Error("Bias must have the same hidden size as input")}},Oy=(e,t,r,i)=>{let n=t.simplified,a=e[0].dims,s=z.size(a),o=a,u=s,d=a.slice(-1)[0],h=i?a.slice(0,-1).concat(1):[],p=!n&&e.length>3,f=e.length>4,g=i&&r>1,y=i&&r>2,b=r>3,E=64,v=Ke(d),w=[{type:12,data:u},{type:12,data:v},{type:12,data:d},{type:1,data:t.epsilon}],k=I=>{let A=[{name:"output_size",type:"u32"},{name:"components",type:"u32"},{name:"hidden_size",type:"u32"},{name:"epsilon",type:"f32"}],O=[N("x",e[0].dataType,e[0].dims,v),N("skip",e[1].dataType,e[1].dims,v),N("gamma",e[2].dataType,e[2].dims,v)];p&&O.push(N("beta",e[3].dataType,e[3].dims,v)),f&&O.push(N("bias",e[4].dataType,e[4].dims,v)),O.push(X("output",e[0].dataType,o,v)),g&&O.push(X("mean_output",1,h)),y&&O.push(X("inv_std_output",1,h)),b&&O.push(X("input_skip_bias_sum",e[0].dataType,o,v));let x=ft(e[0].dataType),D=ft(1,v);return`

      ${I.registerUniforms(A).declareVariables(...O)}
      var<workgroup> sum_shared : array<${D}, ${E}>;
      var<workgroup> sum_squared_shared : array<${D}, ${E}>;

      ${I.mainStart([E,1,1])}
        let ix = local_id.x;
        let iy = global_id.x / ${E};

        let hidden_size_vectorized: u32 = uniforms.hidden_size / uniforms.components;
        var stride = hidden_size_vectorized / ${E};
        let offset = ix * stride + iy * hidden_size_vectorized;
        let offset1d = stride * ix;
        if (ix == ${E-1}) {
          stride = hidden_size_vectorized - stride * ix;
        }
        for (var i: u32 = 0; i < stride; i++) {
          let skip_value = skip[offset + i];
          let bias_value = ${f?"bias[offset1d + i]":x+"(0.0)"};
          let input_value = x[offset + i];
          let value = input_value + skip_value + bias_value;
          ${b?"input_skip_bias_sum[offset + i] = value;":""}
          output[offset + i] = value;
          let f32_value = ${Mn(x,v,"value")};
          sum_shared[ix] += f32_value;
          sum_squared_shared[ix] += f32_value * f32_value;
        }
        workgroupBarrier();

        var reduce_size : u32 = ${E};
        for (var curr_size = reduce_size >> 1;  curr_size > 0; curr_size = reduce_size >> 1) {
          reduce_size = curr_size + (reduce_size & 1);
          if (ix < curr_size) {
            sum_shared[ix] += sum_shared[ix + reduce_size];
            sum_squared_shared[ix] += sum_squared_shared[ix + reduce_size];
          }
          workgroupBarrier();
        }

        let sum = sum_shared[0];
        let square_sum = sum_squared_shared[0];
        let mean = ${yi("sum",v)} / f32(uniforms.hidden_size);
        let inv_std_dev = inverseSqrt(${yi("square_sum",v)} / f32(uniforms.hidden_size) ${n?"":"- mean * mean"} + uniforms.epsilon);
        ${g?"mean_output[global_idx] = mean;":""}
        ${y?"inv_std_output[global_idx] = inv_std_dev;":""}

        for (var i: u32 = 0; i < stride; i++) {
          output[offset + i] = (output[offset + i] ${n?"":`- ${x}(mean)`}) *
            ${x}(inv_std_dev) * gamma[offset1d + i]
            ${p?"+ beta[offset1d + i]":""};
        }
      }`},T=[{dims:o,dataType:e[0].dataType}];return r>1&&T.push({dims:h,dataType:1}),r>2&&T.push({dims:h,dataType:1}),r>3&&T.push({dims:a,dataType:e[0].dataType}),{name:"SkipLayerNormalization",shaderCache:{hint:`${v};${g};${y};${b}`,inputDependencies:e.map((I,A)=>"type")},getShaderSource:k,getRunData:()=>({outputs:T,dispatchGroup:{x:Math.ceil(u/d)},programUniforms:w})}},hv=(e,t)=>{Cy(e.inputs);let r=[0];e.outputCount>1&&r.push(-3),e.outputCount>2&&r.push(-3),e.outputCount>3&&r.push(3),e.compute(Oy(e.inputs,t,e.outputCount,!1),{outputs:r})}}),Ry,ka,zy,zd,By,Ny,pv,fv,B6=M(()=>{"use strict";le(),he(),Xe(),pe(),Ry=(e,t)=>{if(!e||e.length<1)throw new Error("too few inputs");if(t.axes.length!==0){if(t.axes.length!==t.starts.length||t.axes.length!==t.ends.length)throw new Error("axes, starts and ends must have the same length")}else if(t.starts.length!==t.ends.length)throw new Error("starts and ends must have the same length");e.slice(1).forEach((r,i)=>{if(e[i+1].dataType!==6&&e[i+1].dataType!==7)throw new Error(`Input ${i} must be an array of int32 or int64`)})},ka=(e,t)=>{let r=[];if(e.length>t)if(e[t].dataType===7)e[t].getBigInt64Array().forEach(i=>r.push(Number(i)));else if(e[t].dataType===6)e[t].getInt32Array().forEach(i=>r.push(Number(i)));else throw new Error(`Input ${t} must be an array of int32 or int64`);return r},zy=(e,t)=>{if(e.length>1){let r=ka(e,1),i=ka(e,2),n=ka(e,3);return n.length===0&&(n=[...Array(e[0].dims.length).keys()]),Ce({starts:r,ends:i,axes:n})}else return t},zd=(e,t,r,i,n)=>{let a=e;return e<0&&(a+=r[i[t]]),n[t]<0?Math.max(0,Math.min(a,r[i[t]]-1)):Math.max(0,Math.min(a,r[i[t]]))},By=(e,t,r)=>`fn calculateInputIndices(output_indices: ${t.type.indices}) -> ${e.type.indices} {
          var input_indices: ${e.type.indices};
          var carry = 0u;
          for (var i = ${r.length-1}; i >= 0; i--) {
            let input_shape_i = ${Z("uniforms.input_shape","i",r.length)};
            let steps_i = ${Z("uniforms.steps","i",r.length)};
            let signs_i = ${Z("uniforms.signs","i",r.length)};
            let starts_i = ${Z("uniforms.starts","i",r.length)};
            var output_index = ${t.indicesGet("output_indices","i")};
            var input_index = output_index * steps_i + starts_i + carry;
            carry = input_index / input_shape_i;
            input_index = input_index % input_shape_i;
            if (signs_i < 0) {
              input_index = input_shape_i - input_index - 1u + starts_i;
            }
            ${e.indicesSet("input_indices","i","input_index")};
          }
          return input_indices;
      }`,Ny=(e,t)=>{let r=e[0].dims,i=z.size(r),n=t.axes.length>0?z.normalizeAxes(t.axes,r.length):[...Array(r.length).keys()],a=ka(e,4);a.forEach(v=>v!==0||(()=>{throw new Error("step cannot be 0")})),a.length===0&&(a=Array(n.length).fill(1));let s=t.starts.map((v,w)=>zd(v,w,r,n,a)),o=t.ends.map((v,w)=>zd(v,w,r,n,a));if(n.length!==s.length||n.length!==o.length)throw new Error("start, ends and axes should have the same number of elements");if(n.length!==r.length)for(let v=0;v<r.length;++v)n.includes(v)||(s.splice(v,0,0),o.splice(v,0,r[v]),a.splice(v,0,1));let u=a.map(v=>Math.sign(v));a.forEach((v,w,k)=>{if(v<0){let T=(o[w]-s[w])/v,I=s[w],A=I+T*a[w];s[w]=A,o[w]=I,k[w]=-v}});let d=r.slice(0);n.forEach((v,w)=>{d[v]=Math.ceil((o[v]-s[v])/a[v])});let h={dims:d,dataType:e[0].dataType},p=X("output",e[0].dataType,d.length),f=N("input",e[0].dataType,e[0].dims.length),g=z.size(d),y=[{name:"outputSize",type:"u32"},{name:"starts",type:"u32",length:s.length},{name:"signs",type:"i32",length:u.length},{name:"steps",type:"u32",length:a.length}],b=[{type:12,data:g},{type:12,data:s},{type:6,data:u},{type:12,data:a},...ee(e[0].dims,d)],E=v=>`
      ${v.registerUniforms(y).declareVariables(f,p)}
        ${By(f,p,r)}
        ${v.mainStart()}
          ${v.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.outputSize")}
          let output_indices = ${p.offsetToIndices("global_idx")};
          let input_indices = calculateInputIndices(output_indices);
          ${p.setByOffset("global_idx",f.getByIndices("input_indices"))}
      }`;return{name:"Slice",shaderCache:{hint:`${u.length}_${s.length}_${a.length}`,inputDependencies:["rank"]},getShaderSource:E,getRunData:()=>({outputs:[h],dispatchGroup:{x:Math.ceil(i/64)},programUniforms:b})}},pv=(e,t)=>{Ry(e.inputs,t);let r=zy(e.inputs,t);e.compute(Ny(e.inputs,r),{inputs:[0]})},fv=e=>{let t=e.starts,r=e.ends,i=e.axes;return Ce({starts:t,ends:r,axes:i})}}),My,Dy,mv,gv,N6=M(()=>{"use strict";le(),he(),Xe(),_i(),pe(),My=e=>{if(!e||e.length!==1)throw new Error("Softmax op requires 1 input.")},Dy=(e,t)=>{let r=e.inputs[0],i=r.dims,n=z.size(i),a=i.length,s=z.normalizeAxis(t.axis,a),o=s<i.length-1,u,d=[];o?(d=Array.from({length:a},(O,x)=>x),d[s]=a-1,d[a-1]=s,u=e.compute(Gt(r,d),{inputs:[r],outputs:[-1]})[0]):u=r;let h=u.dims,p=h[a-1],f=n/p,g=Ke(p),y=p/g,b=64;f===1&&(b=256);let E=(O,x)=>x===4?`max(max(${O}.x, ${O}.y), max(${O}.z, ${O}.w))`:x===2?`max(${O}.x, ${O}.y)`:x===3?`max(max(${O}.x, ${O}.y), ${O}.z)`:O,v=N("x",u.dataType,u.dims,g),w=X("result",u.dataType,u.dims,g),k=v.type.value,T=ft(u.dataType)==="f32"?`var threadMax = ${k}(-3.4028234663852886e+38f);`:`var threadMax = ${k}(-65504.0h);`,I=O=>`
      var<workgroup> rowMaxShared : ${k};
      var<workgroup> rowSumShared : ${k};
      var<workgroup> threadShared : array<${k}, ${b}>;

      fn getValue(row: i32, col: i32, row_stride: i32) -> ${k} {
        let index = row * row_stride + col;
        return x[index];
      }

      fn setValue(row: i32, col: i32, row_stride: i32, value: ${k}) {
        let index = row * row_stride + col;
        result[index] = value;
      }
      ${O.registerUniform("packedCols","i32").declareVariables(v,w)}
      ${O.mainStart(b)}
        let gindex = i32(global_idx);
        let lindex = i32(local_idx);
        const wg = ${b};
        let row = gindex / wg;
        let cols = uniforms.packedCols;
        let row_stride : i32 = uniforms.packedCols;

        // find the rows max
        ${T}
        for (var col = lindex; col < cols; col += wg) {
          let value = getValue(row, col, row_stride);
          threadMax = max(threadMax, value);
        }
        if (lindex < cols) {
          threadShared[lindex] = threadMax;
        }
        workgroupBarrier();

        var reduceSize = min(cols, wg);
        for (var currSize = reduceSize >> 1;  currSize > 0; currSize = reduceSize >> 1) {
          reduceSize = currSize + (reduceSize & 1);
          if (lindex < currSize) {
            threadShared[lindex] = max(threadShared[lindex], threadShared[lindex + reduceSize]);
          }
          workgroupBarrier();
        }
        if (lindex == 0) {
          rowMaxShared = ${k}(${E("threadShared[0]",g)});
        }
        workgroupBarrier();

        // find the rows sum
        var threadSum = ${k}(0.0);
        for (var col = lindex; col < cols; col += wg) {
          let subExp = exp(getValue(row, col, row_stride) - rowMaxShared);
          threadSum += subExp;
        }
        threadShared[lindex] = threadSum;
        workgroupBarrier();

        for (var currSize = wg >> 1;  currSize > 0; currSize = currSize >> 1) {
          if (lindex < currSize) {
            threadShared[lindex] = threadShared[lindex] + threadShared[lindex + currSize];
          }
          workgroupBarrier();
        }
        if (lindex == 0) {
          rowSumShared = ${k}(${yi("threadShared[0]",g)});
        }
        workgroupBarrier();

        // calculate final value for each element in the row
        for (var col = lindex; col < cols; col += wg) {
          var value = exp(getValue(row, col, row_stride) - rowMaxShared) / rowSumShared;
          // max operation protects against NaN since all values should be >=0
          value = max(value, ${k}(0.0));
          setValue(row, col, row_stride, value);
        }
      }`,A=e.compute({name:"Softmax",shaderCache:{hint:`${g};${b}`,inputDependencies:["type"]},getRunData:()=>({outputs:[{dims:h,dataType:u.dataType}],dispatchGroup:{x:f},programUniforms:[{type:6,data:y}]}),getShaderSource:I},{inputs:[u],outputs:[o?-1:0]})[0];o&&e.compute(Gt(A,d),{inputs:[A]})},mv=(e,t)=>{My(e.inputs),Dy(e,t)},gv=e=>Ce({axis:e.axis})}),Bd,Ly,Py,Uy,yv,M6=M(()=>{"use strict";le(),he(),pe(),Bd=e=>Array.from(e.getBigInt64Array(),Number),Ly=e=>{if(!e||e.length!==2)throw new Error("Tile requires 2 inputs.");if(e[0].dataType!==1&&e[0].dataType!==10&&e[0].dataType!==6&&e[0].dataType!==12)throw new Error("Tile only support float, float16, int32, and uint32 data types");if(e[1].dataType!==7)throw new Error("Tile `repeats` input should be of int64 data type");if(e[1].dims.length!==1)throw new Error("Tile `repeats` input should be 1-D");if(Bd(e[1]).length!==e[0].dims.length)throw new Error("Tile `repeats` input should have same number of elements as rank of input data tensor")},Py=(e,t)=>{let r=[];for(let i=0;i<e.length;++i)r.push(e[i]*t[i]);return r},Uy=(e,t)=>{let r=e[0].dims,i=t??Bd(e[1]),n=Py(r,i),a=z.size(n),s=e[0].dataType,o=N("input",s,r.length),u=X("output",s,n.length),d=h=>`
      const inputShape = ${o.indices(...r)};
      ${h.registerUniform("output_size","u32").declareVariables(o,u)}
      ${h.mainStart()}
      ${h.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.output_size")}
      let output_indices = ${u.offsetToIndices("global_idx")};
      var input_indices: ${o.type.indices};
      for (var i = 0; i < ${r.length}; i++) {
        let input_dim_i = ${o.indicesGet("uniforms.input_shape","i")};
        let input_dim_value = ${u.indicesGet("output_indices","i")}  % input_dim_i;

        ${o.indicesSet("input_indices","i","input_dim_value")}
      }
      ${u.setByOffset("global_idx",o.getByIndices("input_indices"))}
    }`;return{name:"Tile",shaderCache:{hint:`${i}`,inputDependencies:["rank"]},getRunData:()=>({outputs:[{dims:n,dataType:e[0].dataType}],dispatchGroup:{x:Math.ceil(a/64)},programUniforms:[{type:12,data:a},...ee(e[0].dims,n)]}),getShaderSource:d}},yv=e=>{Ly(e.inputs),e.compute(Uy(e.inputs),{inputs:[0]})}}),Fy,Gy,_v,D6=M(()=>{"use strict";le(),he(),pe(),Fy=(e,t,r,i,n)=>{let a=X("output_data",n,r.length,4),s=N("a_data",t[1].dataType,t[1].dims.length,4),o=N("b_data",t[2].dataType,t[2].dims.length,4),u=N("c_data",t[0].dataType,t[0].dims.length,4),d,h=(p,f,g)=>`select(${f}, ${p}, ${g})`;if(!i)d=a.setByOffset("global_idx",h(s.getByOffset("global_idx"),o.getByOffset("global_idx"),u.getByOffset("global_idx")));else{let p=(f,g,y="")=>{let b=`a_data[index_a${g}][component_a${g}]`,E=`b_data[index_b${g}][component_b${g}]`,v=`bool(c_data[index_c${g}] & (0xffu << (component_c${g} * 8)))`;return`
            let output_indices${g} = ${a.offsetToIndices(`global_idx * 4u + ${g}u`)};
            let offset_a${g} = ${s.broadcastedIndicesToOffset(`output_indices${g}`,a)};
            let offset_b${g} = ${o.broadcastedIndicesToOffset(`output_indices${g}`,a)};
            let offset_c${g} = ${u.broadcastedIndicesToOffset(`output_indices${g}`,a)};
            let index_a${g} = offset_a${g} / 4u;
            let index_b${g} = offset_b${g} / 4u;
            let index_c${g} = offset_c${g} / 4u;
            let component_a${g} = offset_a${g} % 4u;
            let component_b${g} = offset_b${g} % 4u;
            let component_c${g} = offset_c${g} % 4u;
            ${f}[${g}] = ${y}(${h(b,E,v)});
          `};n===9?d=`
            var data = vec4<u32>(0);
            ${p("data",0,"u32")}
            ${p("data",1,"u32")}
            ${p("data",2,"u32")}
            ${p("data",3,"u32")}
            output_data[global_idx] = dot(vec4<u32>(0x1, 0x100, 0x10000, 0x1000000), vec4<u32>(data));`:d=`
            ${p("output_data[global_idx]",0)}
            ${p("output_data[global_idx]",1)}
            ${p("output_data[global_idx]",2)}
            ${p("output_data[global_idx]",3)}
          `}return`
        ${e.registerUniform("vec_size","u32").declareVariables(u,s,o,a)}
        ${e.mainStart()}
        ${e.guardAgainstOutOfBoundsWorkgroupSizes("uniforms.vec_size")}
        ${d}
      }`},Gy=e=>{let t=e[1].dims,r=e[2].dims,i=e[0].dims,n=e[1].dataType,a=!(z.areEqual(t,r)&&z.areEqual(r,i)),s=t,o=z.size(t);if(a){let d=Dn.calcShape(Dn.calcShape(t,r,!1),i,!1);if(!d)throw new Error("Can't perform where op on the given tensors");s=d,o=z.size(s)}let u=Math.ceil(o/4);return{name:"Where",shaderCache:{inputDependencies:["rank","rank","rank"]},getShaderSource:d=>Fy(d,e,s,a,n),getRunData:()=>({outputs:[{dims:s,dataType:n}],dispatchGroup:{x:Math.ceil(o/64/4)},programUniforms:[{type:12,data:u},...ee(i,t,r,s)]})}},_v=e=>{e.compute(Gy(e.inputs))}}),wv,L6=M(()=>{"use strict";ZE(),yc(),QE(),JE(),e6(),t6(),r6(),o6(),l6(),d6(),c6(),h6(),p6(),f6(),m6(),g6(),y6(),_6(),w6(),v6(),b6(),$6(),x6(),E6(),k6(),T6(),Lw(),S6(),I6(),A6(),C6(),O6(),gc(),R6(),Vw(),z6(),B6(),N6(),Fw(),M6(),_i(),_c(),D6(),wv=new Map([["Abs",[l_]],["Acos",[d_]],["Acosh",[c_]],["Add",[j_]],["ArgMax",[a_,Wd]],["ArgMin",[n_,Wd]],["Asin",[h_]],["Asinh",[p_]],["Atan",[f_]],["Atanh",[m_]],["Attention",[s_]],["AveragePool",[Qw,Zw]],["BatchNormalization",[o_]],["BiasAdd",[u_]],["BiasSplitGelu",[q_]],["Cast",[y_,g_]],["Ceil",[w_]],["Clip",[__]],["Concat",[rw,iw]],["Conv",[Yd,Xd]],["ConvTranspose",[pw,hw]],["Cos",[v_]],["Cosh",[b_]],["CumSum",[fw,mw]],["DepthToSpace",[gw,yw]],["DequantizeLinear",[av,sv]],["DFT",[_w,ww]],["Div",[H_]],["Einsum",[vw,bw]],["Elu",[$_,Ca]],["Equal",[K_]],["Erf",[x_]],["Exp",[E_]],["Expand",[$w]],["FastGelu",[xw]],["Floor",[k_]],["FusedConv",[Yd,Xd]],["Gather",[kw,Ew]],["GatherElements",[Ow,Cw]],["GatherBlockQuantized",[Iw,Aw]],["GatherND",[Tw,Sw]],["Gelu",[T_]],["Gemm",[zw,Rw]],["GlobalAveragePool",[ev,Jw]],["GlobalMaxPool",[nv,iv]],["Greater",[Q_]],["GreaterOrEqual",[ew]],["GridSample",[Bw,Nw]],["GroupQueryAttention",[Ww]],["HardSigmoid",[B_,z_]],["HardSwish",[N_]],["InstanceNormalization",[qw]],["LayerNormalization",[jw]],["LeakyRelu",[S_,Ca]],["Less",[J_]],["LessOrEqual",[tw]],["Log",[V_]],["MatMul",[Hw]],["MatMulNBits",[Kw,Xw]],["MaxPool",[tv,rv]],["Mul",[X_]],["MultiHeadAttention",[Dw,Mw]],["Neg",[A_]],["Not",[I_]],["Pad",[Yw]],["Pow",[Y_]],["QuickGelu",[W_,Ca]],["Range",[ov]],["Reciprocal",[C_]],["ReduceMin",[J3]],["ReduceMean",[K3]],["ReduceMax",[Q3]],["ReduceSum",[t_]],["ReduceProd",[e_]],["ReduceL1",[X3]],["ReduceL2",[Y3]],["ReduceLogSum",[i_]],["ReduceLogSumExp",[Z3]],["ReduceSumSquare",[r_]],["Relu",[O_]],["Resize",[dv,cv]],["RotaryEmbedding",[Gw]],["ScatterND",[lv,uv]],["Sigmoid",[R_]],["Sin",[M_]],["Sinh",[D_]],["Slice",[pv,fv]],["SkipLayerNormalization",[hv]],["Split",[Pw,Uw]],["Sqrt",[L_]],["Softmax",[mv,gv]],["Sub",[Z_]],["Tan",[P_]],["Tanh",[U_]],["ThresholdedRelu",[G_,Ca]],["Tile",[yv]],["Transpose",[M3,D3]],["Where",[_v]]])}),vv,P6=M(()=>{"use strict";Vt(),Qr(),pe(),vv=class{constructor(e){this.backend=e,this.repo=new Map,this.attributesBound=!1}getArtifact(e){return this.repo.get(e)}setArtifact(e,t){this.repo.set(e,t)}run(e,t,r,i,n){er(e.programInfo.name);let a=this.backend.device,s=this.backend.getComputePassEncoder();this.backend.writeTimestamp(this.backend.pendingDispatchNumber*2);let o=[];for(let d of t)o.push({binding:o.length,resource:{buffer:d.buffer}});for(let d of r)o.push({binding:o.length,resource:{buffer:d.buffer}});n&&o.push({binding:o.length,resource:n});let u=a.createBindGroup({layout:e.computePipeline.getBindGroupLayout(0),entries:o,label:e.programInfo.name});if(this.backend.sessionStatus==="capturing"){let d={kernelId:this.backend.currentKernelId,computePipeline:e.computePipeline,bindGroup:u,dispatchGroup:i};this.backend.capturedCommandList.get(this.backend.currentSessionId).push(d)}s.setPipeline(e.computePipeline),s.setBindGroup(0,u),s.dispatchWorkgroups(...i),this.backend.writeTimestamp(this.backend.pendingDispatchNumber*2+1),this.backend.pendingDispatchNumber++,(this.backend.pendingDispatchNumber>=this.backend.maxDispatchNumber||this.backend.queryType==="at-passes")&&this.backend.endComputePass(),this.backend.pendingDispatchNumber>=this.backend.maxDispatchNumber&&this.backend.flush(),Ft(e.programInfo.name)}dispose(){}build(e,t){er(e.name);let r=this.backend.device,i=[];[{feature:"shader-f16",extension:"f16"},{feature:"subgroups",extension:"subgroups"}].forEach(d=>{r.features.has(d.feature)&&i.push(`enable ${d.extension};`)});let n=N3(t,this.backend.device.limits),a=e.getShaderSource(n),s=`${i.join(`
`)}
${n.additionalImplementations}
${a}`,o=r.createShaderModule({code:s,label:e.name});xe("verbose",()=>`[WebGPU] ${e.name} shader code: ${s}`);let u=r.createComputePipeline({compute:{module:o,entryPoint:"main"},layout:"auto",label:e.name});return Ft(e.name),{programInfo:e,computePipeline:u,uniformVariablesInfo:n.variablesInfo}}normalizeDispatchGroupSize(e){let t=typeof e=="number"?e:e.x,r=typeof e=="number"?1:e.y||1,i=typeof e=="number"?1:e.z||1,n=this.backend.device.limits.maxComputeWorkgroupsPerDimension;if(t<=n&&r<=n&&i<=n)return[t,r,i];let a=t*r*i,s=Math.ceil(Math.sqrt(a));if(s>n){if(s=Math.ceil(Math.cbrt(a)),s>n)throw new Error("Total dispatch size exceeds WebGPU maximum.");return[s,s,s]}else return[s,s,1]}}}),bv={};Pn(bv,{WebGpuBackend:()=>$v});var Vy,Wy,qy,$v,U6=M(()=>{"use strict";Vt(),le(),Qr(),C3(),XE(),L6(),P6(),Vy=(e,t)=>{if(t.length!==e.length)throw new Error(`inputDependencies length ${t.length} is not equal to inputTensors length ${e.length}.`);let r=[];for(let i=0;i<e.length;++i){let n=e[i].dataType;switch(t[i]){case"none":{r.push("");break}case"type":{r.push(`${n}`);break}case"rank":{let a=e[i].dims.length;r.push(`${n};${a}`);break}case"dims":{let a=e[i].dims.join(",");r.push(`${n};${a}`);break}default:throw new Error(`unsupported input dependency: ${t[i]}`)}}return r.join("|")},Wy=(e,t,r)=>{let i=e.name;return e.shaderCache?.hint&&(i+="["+e.shaderCache.hint+"]"),i+=":"+r+`:${Vy(t,e.shaderCache?.inputDependencies??new Array(t.length).fill("dims"))}`,i},qy=class{constructor(e){e&&(this.architecture=e.architecture,this.vendor=e.vendor)}isArchitecture(e){return this.architecture===e}isVendor(e){return this.vendor===e}},$v=class{constructor(){this.currentSessionId=null,this.currentKernelId=null,this.commandEncoder=null,this.computePassEncoder=null,this.maxDispatchNumber=16,this.pendingDispatchNumber=0,this.pendingKernels=[],this.pendingQueries=new Map,this.sessionStatus="default",this.capturedCommandList=new Map,this.capturedPendingKernels=new Map,this.sessionExternalDataMapping=new Map}get currentKernelCustomData(){if(this.currentKernelId===null)throw new Error("currentKernelCustomData(): currentKernelId is null. (should not happen)");let e=this.kernelCustomData.get(this.currentKernelId);return e||(e={},this.kernelCustomData.set(this.currentKernelId,e)),e}async initialize(e,t){this.env=e;let r=[],i={requiredLimits:{maxComputeWorkgroupStorageSize:t.limits.maxComputeWorkgroupStorageSize,maxComputeWorkgroupsPerDimension:t.limits.maxComputeWorkgroupsPerDimension,maxStorageBufferBindingSize:t.limits.maxStorageBufferBindingSize,maxBufferSize:t.limits.maxBufferSize,maxComputeInvocationsPerWorkgroup:t.limits.maxComputeInvocationsPerWorkgroup,maxComputeWorkgroupSizeX:t.limits.maxComputeWorkgroupSizeX,maxComputeWorkgroupSizeY:t.limits.maxComputeWorkgroupSizeY,maxComputeWorkgroupSizeZ:t.limits.maxComputeWorkgroupSizeZ},requiredFeatures:r},n=o=>t.features.has(o)&&r.push(o)&&!0;n("chromium-experimental-timestamp-query-inside-passes")||n("timestamp-query"),n("shader-f16"),n("subgroups"),this.device=await t.requestDevice(i);let a=t,s=t.info??(typeof a.requestAdapterInfo=="function"?await a.requestAdapterInfo():void 0);this.adapterInfo=new qy(s),this.gpuDataManager=z3(this),this.programManager=new vv(this),this.kernels=new Map,this.kernelPersistentData=new Map,this.kernelCustomData=new Map,hc(e.logLevel,!!e.debug),this.device.onuncapturederror=o=>{o.error instanceof GPUValidationError&&console.error(`An uncaught WebGPU validation error was raised: ${o.error.message}`)},Object.defineProperty(this.env.webgpu,"device",{value:this.device,writable:!1,enumerable:!0,configurable:!0}),Object.defineProperty(this.env.webgpu,"adapter",{value:t,writable:!1,enumerable:!0,configurable:!1}),this.setQueryType()}dispose(){typeof this.querySet<"u"&&this.querySet.destroy(),this.gpuDataManager.dispose(),this.device&&this.env?.webgpu&&this.device.lost.then(()=>{delete this.env.webgpu.device})}getCommandEncoder(){return this.commandEncoder||(this.commandEncoder=this.device.createCommandEncoder()),this.commandEncoder}getComputePassEncoder(){if(!this.computePassEncoder){let e=this.getCommandEncoder(),t={};this.queryType==="at-passes"&&(t.timestampWrites={querySet:this.querySet,beginningOfPassWriteIndex:this.pendingDispatchNumber*2,endOfPassWriteIndex:this.pendingDispatchNumber*2+1}),this.computePassEncoder=e.beginComputePass(t)}return this.computePassEncoder}endComputePass(){this.computePassEncoder&&(this.computePassEncoder.end(),this.computePassEncoder=null)}flush(){if(!this.commandEncoder)return;er(),this.endComputePass();let e;this.queryType!=="none"&&(this.commandEncoder.resolveQuerySet(this.querySet,0,this.pendingDispatchNumber*2,this.queryResolveBuffer,0),e=this.device.createBuffer({size:this.pendingDispatchNumber*2*8,usage:GPUBufferUsage.MAP_READ|GPUBufferUsage.COPY_DST}),this.pendingQueries.set(e,this.pendingKernels),this.pendingKernels=[],this.commandEncoder.copyBufferToBuffer(this.queryResolveBuffer,0,e,0,this.pendingDispatchNumber*2*8)),this.device.queue.submit([this.commandEncoder.finish()]),this.gpuDataManager.refreshPendingBuffers(),this.commandEncoder=null,this.pendingDispatchNumber=0,this.queryType!=="none"&&e.mapAsync(GPUMapMode.READ).then(()=>{let t=new BigUint64Array(e.getMappedRange()),r=this.pendingQueries.get(e);for(let i=0;i<t.length/2;i++){let n=r[i],a=n.kernelId,s=this.kernels.get(a),o=s.kernelType,u=s.kernelName,d=n.programName,h=n.inputTensorViews,p=n.outputTensorViews,f=t[i*2],g=t[i*2+1];typeof this.queryTimeBase>"u"&&(this.queryTimeBase=f);let y=Number(f-this.queryTimeBase),b=Number(g-this.queryTimeBase);if(!Number.isSafeInteger(y)||!Number.isSafeInteger(b))throw new RangeError("incorrect timestamp range");if(this.env.webgpu.profiling?.ondata)this.env.webgpu.profiling.ondata({version:1,inputsMetadata:h.map(E=>({dims:E.dims,dataType:Zr(E.dataType)})),outputsMetadata:p.map(E=>({dims:E.dims,dataType:Zr(E.dataType)})),kernelId:a,kernelType:o,kernelName:u,programName:d,startTime:y,endTime:b});else{let E="";h.forEach((w,k)=>{E+=`input[${k}]: [${w.dims}] | ${Zr(w.dataType)}, `});let v="";p.forEach((w,k)=>{v+=`output[${k}]: [${w.dims}] | ${Zr(w.dataType)}, `}),console.log(`[profiling] kernel "${a}|${o}|${u}|${d}" ${E}${v}start time: ${y} ns, execution time: ${b-y} ns`)}po("GPU",`${d}::${f}::${g}`)}e.unmap(),this.pendingQueries.delete(e)}),Ft()}run(e,t,r,i,n,a){er(e.name);let s=[];for(let w=0;w<t.length;++w){let k=t[w].data;if(k===0)continue;let T=this.gpuDataManager.get(k);if(!T)throw new Error(`no GPU data for input: ${k}`);s.push(T)}let{outputs:o,dispatchGroup:u,programUniforms:d}=e.getRunData(t),h=r.length===0?o.map((w,k)=>k):r;if(h.length!==o.length)throw new Error(`Output size ${h.length} must be equal to ${o.length}.`);let p=[],f=[];for(let w=0;w<o.length;++w){if(!Number.isInteger(h[w])||h[w]<-3||h[w]>=a)throw new Error(`Invalid output index: ${h[w]}`);if(h[w]===-3)continue;let k=h[w]===-1,T=h[w]===-2,I=k||T?n(o[w].dataType,o[w].dims):i(h[w],o[w].dataType,o[w].dims);if(p.push(I),I.data===0)continue;let A=this.gpuDataManager.get(I.data);if(!A)throw new Error(`no GPU data for output: ${I.data}`);if(k&&this.temporaryData.push(A),T){let O=this.kernelPersistentData.get(this.currentKernelId);O||(O=[],this.kernelPersistentData.set(this.currentKernelId,O)),O.push(A)}f.push(A)}if(s.length!==t.length||f.length!==p.length){if(f.length===0)return Ft(e.name),p;throw new Error(`Program ${e.name} has zero-sized tensor(s) in inputs or outputs. This is not supported now.`)}let g;if(d){let w=0,k=[];d.forEach(O=>{let x=typeof O.data=="number"?[O.data]:O.data;if(x.length===0)return;let D=O.type===10?2:4,V,te;O.type===10?(te=x.length>4?16:x.length>2?8:x.length*D,V=x.length>4?16:D*x.length):(te=x.length<=2?x.length*D:16,V=16),w=Math.ceil(w/te)*te,k.push(w);let Y=O.type===10?8:4;w+=x.length>4?Math.ceil(x.length/Y)*V:x.length*D});let T=16;w=Math.ceil(w/T)*T;let I=new ArrayBuffer(w);d.forEach((O,x)=>{let D=k[x],V=typeof O.data=="number"?[O.data]:O.data;if(O.type===6)new Int32Array(I,D,V.length).set(V);else if(O.type===12)new Uint32Array(I,D,V.length).set(V);else if(O.type===10)new Uint16Array(I,D,V.length).set(V);else if(O.type===1)new Float32Array(I,D,V.length).set(V);else throw new Error(`Unsupported uniform type: ${Zr(O.type)}`)});let A=this.gpuDataManager.create(w,GPUBufferUsage.COPY_DST|GPUBufferUsage.UNIFORM);this.device.queue.writeBuffer(A.buffer,0,I,0,w),this.gpuDataManager.release(A.id),g={offset:0,size:w,buffer:A.buffer}}let y=this.programManager.normalizeDispatchGroupSize(u),b=y[1]===1&&y[2]===1,E=Wy(e,t,b),v=this.programManager.getArtifact(E);if(v||(v=this.programManager.build(e,y),this.programManager.setArtifact(E,v),xe("info",()=>`[artifact] key: ${E}, programName: ${e.name}`)),d&&v.uniformVariablesInfo){if(d.length!==v.uniformVariablesInfo.length)throw new Error(`Uniform variables count mismatch: expect ${v.uniformVariablesInfo.length}, got ${d.length} in program "${v.programInfo.name}".`);for(let w=0;w<d.length;w++){let k=d[w],T=k.type,I=typeof k.data=="number"?1:k.data.length,[A,O]=v.uniformVariablesInfo[w];if(T!==A||I!==O)throw new Error(`Uniform variable ${w} mismatch: expect type ${A} with size ${O}, got type ${T} with size ${I} in program "${v.programInfo.name}".`)}}if(xe("info",()=>`[ProgramManager] run "${e.name}" (key=${E}) with ${y[0]}x${y[1]}x${y[2]}`),this.queryType!=="none"||this.sessionStatus==="capturing"){let w={kernelId:this.currentKernelId,programName:v.programInfo.name,inputTensorViews:t,outputTensorViews:p};this.pendingKernels.push(w),this.sessionStatus==="capturing"&&this.capturedPendingKernels.get(this.currentSessionId).push(w)}return this.programManager.run(v,s,f,y,g),Ft(e.name),p}upload(e,t){this.gpuDataManager.upload(e,t)}memcpy(e,t){this.gpuDataManager.memcpy(e,t)}async download(e,t){await this.gpuDataManager.download(e,t)}alloc(e){return this.gpuDataManager.create(e).id}free(e){return this.gpuDataManager.release(e)}createKernel(e,t,r,i){let n=wv.get(e);if(!n)throw new Error(`kernel not implemented: ${e}`);let a={kernelType:e,kernelName:i,kernelEntry:n[0],attributes:[n[1],r]};this.kernels.set(t,a)}releaseKernel(e){let t=this.kernelPersistentData.get(e);if(t){for(let r of t)this.gpuDataManager.release(r.id);this.kernelPersistentData.delete(e)}this.kernelCustomData.delete(e),this.kernels.delete(e)}computeKernel(e,t,r){let i=this.kernels.get(e);if(!i)throw new Error(`kernel not created: ${e}`);let n=i.kernelType,a=i.kernelName,s=i.kernelEntry,o=i.attributes;if(this.currentKernelId!==null)throw new Error(`kernel "[${n}] ${a}" is not allowed to be called recursively`);this.currentKernelId=e,o[0]&&(o[1]=o[0](o[1]),o[0]=void 0),xe("info",()=>`[WebGPU] Start to run kernel "[${n}] ${a}"...`);let u=this.env.debug;this.temporaryData=[];try{return u&&this.device.pushErrorScope("validation"),s(t,o[1]),0}catch(d){return r.push(Promise.resolve(`[WebGPU] Kernel "[${n}] ${a}" failed. ${d}`)),1}finally{u&&r.push(this.device.popErrorScope().then(d=>d?`GPU validation error for kernel "[${n}] ${a}": ${d.message}`:null));for(let d of this.temporaryData)this.gpuDataManager.release(d.id);this.temporaryData=[],this.currentKernelId=null}}registerBuffer(e,t,r,i){let n=this.sessionExternalDataMapping.get(e);n||(n=new Map,this.sessionExternalDataMapping.set(e,n));let a=n.get(t),s=this.gpuDataManager.registerExternalBuffer(r,i,a);return n.set(t,[s,r]),s}unregisterBuffers(e){let t=this.sessionExternalDataMapping.get(e);t&&(t.forEach(r=>this.gpuDataManager.unregisterExternalBuffer(r[0])),this.sessionExternalDataMapping.delete(e))}getBuffer(e){let t=this.gpuDataManager.get(e);if(!t)throw new Error(`no GPU data for buffer: ${e}`);return t.buffer}createDownloader(e,t,r){return async()=>{let i=await Fd(this,e,t);return pc(i.buffer,r)}}writeTimestamp(e){this.queryType==="inside-passes"&&this.computePassEncoder.writeTimestamp(this.querySet,e)}setQueryType(){this.queryType="none",(this.env.webgpu.profiling?.mode==="default"||(typeof this.env.trace>"u"?this.env.wasm.trace:this.env.trace))&&(this.device.features.has("chromium-experimental-timestamp-query-inside-passes")?this.queryType="inside-passes":this.device.features.has("timestamp-query")&&(this.queryType="at-passes"),this.queryType!=="none"&&typeof this.querySet>"u"&&(this.querySet=this.device.createQuerySet({type:"timestamp",count:this.maxDispatchNumber*2}),this.queryResolveBuffer=this.device.createBuffer({size:this.maxDispatchNumber*2*8,usage:GPUBufferUsage.COPY_SRC|GPUBufferUsage.QUERY_RESOLVE})))}captureBegin(){xe("info","captureBegin"),this.capturedCommandList.get(this.currentSessionId)||this.capturedCommandList.set(this.currentSessionId,[]),this.capturedPendingKernels.get(this.currentSessionId)||this.capturedPendingKernels.set(this.currentSessionId,[]),this.flush(),this.sessionStatus="capturing"}captureEnd(){xe("info","captureEnd"),this.flush(),this.sessionStatus="default"}replay(){xe("info","replay"),this.sessionStatus="replaying";let e=this.capturedCommandList.get(this.currentSessionId),t=this.capturedPendingKernels.get(this.currentSessionId),r=e.length;this.pendingKernels=[];for(let i=0;i<r;i++){let n=this.getComputePassEncoder(),a=e[i];this.writeTimestamp(this.pendingDispatchNumber*2),n.setPipeline(a.computePipeline),n.setBindGroup(0,a.bindGroup),n.dispatchWorkgroups(...a.dispatchGroup),this.writeTimestamp(this.pendingDispatchNumber*2+1),this.pendingDispatchNumber++,this.queryType!=="none"&&this.pendingKernels.push(t[i]),(this.pendingDispatchNumber>=this.maxDispatchNumber||this.queryType==="at-passes")&&this.endComputePass(),this.pendingDispatchNumber>=this.maxDispatchNumber&&this.flush()}this.flush(),this.sessionStatus="default"}onCreateSession(){this.gpuDataManager.onCreateSession()}onReleaseSession(e){this.unregisterBuffers(e),this.capturedCommandList.has(e)&&this.capturedCommandList.delete(e),this.capturedPendingKernels.has(e)&&this.capturedPendingKernels.delete(e),this.gpuDataManager.onReleaseSession(e)}onRunStart(e){this.currentSessionId=e,this.setQueryType()}}}),xv={};Pn(xv,{init:()=>Ev});var oo,jy,Ev,F6=M(()=>{"use strict";le(),Qr(),he(),KE(),oo=class kv{constructor(t,r,i,n){this.module=t,this.dataType=r,this.data=i,this.dims=n}getFloat32Array(){if(this.dataType!==1)throw new Error("Invalid data type");let t=z.size(this.dims);return t===0?new Float32Array:new Float32Array(this.module.HEAP8.buffer,this.data,t)}getBigInt64Array(){if(this.dataType!==7)throw new Error("Invalid data type");let t=z.size(this.dims);return t===0?new BigInt64Array:new BigInt64Array(this.module.HEAP8.buffer,this.data,t)}getInt32Array(){if(this.dataType!==6)throw new Error("Invalid data type");let t=z.size(this.dims);return t===0?new Int32Array:new Int32Array(this.module.HEAP8.buffer,this.data,t)}getUint16Array(){if(this.dataType!==10&&this.dataType!==4)throw new Error("Invalid data type");let t=z.size(this.dims);return t===0?new Uint16Array:new Uint16Array(this.module.HEAP8.buffer,this.data,t)}reshape(t){if(z.size(t)!==z.size(this.dims))throw new Error("Invalid new shape");return new kv(this.module,this.dataType,this.data,t)}},jy=class{constructor(e,t,r){this.module=e,this.backend=t,this.customDataOffset=0,this.customDataSize=0,this.adapterInfo=t.adapterInfo,this.deviceLimits=t.device.limits;let i=e.PTR_SIZE,n=r/e.PTR_SIZE,a=i===4?"i32":"i64";this.opKernelContext=Number(e.getValue(i*n++,a));let s=Number(e.getValue(i*n++,a));this.outputCount=Number(e.getValue(i*n++,a)),this.customDataOffset=Number(e.getValue(i*n++,"*")),this.customDataSize=Number(e.getValue(i*n++,a));let o=[];for(let u=0;u<s;u++){let d=Number(e.getValue(i*n++,a)),h=Number(e.getValue(i*n++,"*")),p=Number(e.getValue(i*n++,a)),f=[];for(let g=0;g<p;g++)f.push(Number(e.getValue(i*n++,a)));o.push(new oo(e,d,h,f))}this.inputs=o}get kernelCustomData(){return this.backend.currentKernelCustomData}get customDataBuffer(){return this.module.HEAPU8.subarray(this.customDataOffset,this.customDataOffset+this.customDataSize)}compute(e,t){let r=t?.inputs?.map(s=>typeof s=="number"?this.inputs[s]:s)??this.inputs,i=t?.outputs??[],n=(s,o,u)=>new oo(this.module,o,this.output(s,u),u),a=(s,o)=>{let u=Xi(s,o);if(!u)throw new Error(`Unsupported data type: ${s}`);let d=u>0?this.backend.gpuDataManager.create(u).id:0;return new oo(this.module,s,d,o)};return this.backend.run(e,r,i,n,a,this.outputCount)}output(e,t){let r=this.module.stackSave();try{let i=this.module.PTR_SIZE,n=i===4?"i32":"i64",a=this.module.stackAlloc((1+t.length)*i);this.module.setValue(a,t.length,n);for(let s=0;s<t.length;s++)this.module.setValue(a+i*(s+1),t[s],n);return this.module._JsepOutput(this.opKernelContext,e,a)}catch(i){throw new Error(`Failed to generate kernel's output[${e}] with dims [${t}]. If you are running with pre-allocated output, please make sure the output type/dims are correct. Error: ${i}`)}finally{this.module.stackRestore(r)}}},Ev=async(e,t,r,i)=>{let n=t.jsepInit;if(!n)throw new Error("Failed to initialize JSEP. The WebAssembly module is not built with JSEP support.");if(e==="webgpu"){let a=(U6(),za(bv)).WebGpuBackend,s=new a;await s.initialize(r,i),n("webgpu",[s,o=>s.alloc(Number(o)),o=>s.free(o),(o,u,d,h=!1)=>{if(h)xe("verbose",()=>`[WebGPU] jsepCopyGpuToGpu: src=${Number(o)}, dst=${Number(u)}, size=${Number(d)}`),s.memcpy(Number(o),Number(u));else{xe("verbose",()=>`[WebGPU] jsepCopyCpuToGpu: dataOffset=${Number(o)}, gpuDataId=${Number(u)}, size=${Number(d)}`);let p=t.HEAPU8.subarray(Number(o>>>0),Number(o>>>0)+Number(d));s.upload(Number(u),p)}},async(o,u,d)=>{xe("verbose",()=>`[WebGPU] jsepCopyGpuToCpu: gpuDataId=${o}, dataOffset=${u}, size=${d}`),await s.download(Number(o),()=>t.HEAPU8.subarray(Number(u)>>>0,Number(u+d)>>>0))},(o,u,d)=>s.createKernel(o,Number(u),d,t.UTF8ToString(t._JsepGetNodeName(Number(u)))),o=>s.releaseKernel(o),(o,u,d,h)=>{xe("verbose",()=>`[WebGPU] jsepRun: sessionHandle=${d}, kernel=${o}, contextDataOffset=${u}`);let p=new jy(t,s,Number(u));return s.computeKernel(Number(o),p,h)},()=>s.captureBegin(),()=>s.captureEnd(),()=>s.replay()])}else{let a=new R3(r);n("webnn",[a,()=>a.reserveTensorId(),s=>a.releaseTensorId(s),async(s,o,u,d,h)=>a.ensureTensor(s,o,u,d,h),(s,o)=>{a.uploadTensor(s,o)},async(s,o)=>a.downloadTensor(s,o),(s,o)=>a.registerMLContext(s,o),!!r.trace])}}}),Hy,Ec,kc,mi,Ky,Nd,vo,Tc,Sc,Ta,Xy,Wi,Tv,Sv,Md,Ic,Ac,Cc,Iv=M(()=>{"use strict";Vt(),qE(),jE(),le(),tn(),uc(),cc(),Hy=(e,t)=>{Ae()._OrtInit(e,t)!==0&&Se("Can't initialize onnxruntime.")},Ec=async e=>{Hy(e.wasm.numThreads,mo(e.logLevel))},kc=async(e,t)=>{Ae().asyncInit?.();let r=e.webgpu.adapter;if(t==="webgpu"){if(typeof navigator>"u"||!navigator.gpu)throw new Error("WebGPU is not supported in current environment");if(r){if(typeof r.limits!="object"||typeof r.features!="object"||typeof r.requestDevice!="function")throw new Error("Invalid GPU adapter set in `env.webgpu.adapter`. It must be a GPUAdapter object.")}else{let i=e.webgpu.powerPreference;if(i!==void 0&&i!=="low-power"&&i!=="high-performance")throw new Error(`Invalid powerPreference setting: "${i}"`);let n=e.webgpu.forceFallbackAdapter;if(n!==void 0&&typeof n!="boolean")throw new Error(`Invalid forceFallbackAdapter setting: "${n}"`);if(r=await navigator.gpu.requestAdapter({powerPreference:i,forceFallbackAdapter:n}),!r)throw new Error('Failed to get GPU adapter. You may need to enable flag "--enable-unsafe-webgpu" if you are using Chrome.')}}if(t==="webnn"&&(typeof navigator>"u"||!navigator.ml))throw new Error("WebNN is not supported in current environment");{let i=(F6(),za(xv)).init;t==="webgpu"&&await i("webgpu",Ae(),e,r),t==="webnn"&&await i("webnn",Ae(),e)}},mi=new Map,Ky=e=>{let t=Ae(),r=t.stackSave();try{let i=t.PTR_SIZE,n=t.stackAlloc(2*i);t._OrtGetInputOutputCount(e,n,n+i)!==0&&Se("Can't get session input/output count.");let a=i===4?"i32":"i64";return[Number(t.getValue(n,a)),Number(t.getValue(n+i,a))]}finally{t.stackRestore(r)}},Nd=(e,t)=>{let r=Ae(),i=r.stackSave(),n=0;try{let a=r.PTR_SIZE,s=r.stackAlloc(2*a);r._OrtGetInputOutputMetadata(e,t,s,s+a)!==0&&Se("Can't get session input/output metadata.");let o=Number(r.getValue(s,"*"));n=Number(r.getValue(s+a,"*"));let u=r.HEAP32[n/4];if(u===0)return[o,0];let d=r.HEAPU32[n/4+1],h=[];for(let p=0;p<d;p++){let f=Number(r.getValue(n+8+p*a,"*"));h.push(f!==0?r.UTF8ToString(f):Number(r.getValue(n+8+(p+d)*a,"*")))}return[o,u,h]}finally{r.stackRestore(i),n!==0&&r._OrtFree(n)}},vo=e=>{let t=Ae(),r=t._malloc(e.byteLength);if(r===0)throw new Error(`Can't create a session. failed to allocate a buffer of size ${e.byteLength}.`);return t.HEAPU8.set(e,r),[r,e.byteLength]},Tc=async(e,t)=>{let r,i,n=Ae();Array.isArray(e)?[r,i]=e:e.buffer===n.HEAPU8.buffer?[r,i]=[e.byteOffset,e.byteLength]:[r,i]=vo(e);let a=0,s=0,o=0,u=[],d=[],h=[];try{if([s,u]=await T3(t),t?.externalData&&n.mountExternalData){let T=[];for(let I of t.externalData){let A=typeof I=="string"?I:I.path,O=typeof I=="string"?I:I.data;T.push(xo(O).then(x=>{n.mountExternalData(A,x)}))}await Promise.all(T)}for(let T of t?.executionProviders??[])if((typeof T=="string"?T:T.name)==="webnn"){if(n.shouldTransferToMLTensor=!1,typeof T!="string"){let I=T,A=I?.context,O=I?.gpuDevice,x=I?.deviceType,D=I?.powerPreference;A?n.currentContext=A:O?n.currentContext=await n.webnnCreateMLContext(O):n.currentContext=await n.webnnCreateMLContext({deviceType:x,powerPreference:D})}else n.currentContext=await n.webnnCreateMLContext();break}a=await n._OrtCreateSession(r,i,s),n.webgpuOnCreateSession?.(a),a===0&&Se("Can't create a session."),n.jsepOnCreateSession?.(),n.currentContext&&(n.webnnRegisterMLContext(a,n.currentContext),n.currentContext=void 0,n.shouldTransferToMLTensor=!0);let[p,f]=Ky(a),g=!!t?.enableGraphCapture,y=[],b=[],E=[],v=[],w=[];for(let T=0;T<p;T++){let[I,A,O]=Nd(a,T);I===0&&Se("Can't get an input name."),d.push(I);let x=n.UTF8ToString(I);y.push(x),E.push(A===0?{name:x,isTensor:!1}:{name:x,isTensor:!0,type:Zr(A),shape:O})}for(let T=0;T<f;T++){let[I,A,O]=Nd(a,T+p);I===0&&Se("Can't get an output name."),h.push(I);let x=n.UTF8ToString(I);b.push(x),v.push(A===0?{name:x,isTensor:!1}:{name:x,isTensor:!0,type:Zr(A),shape:O});{if(g&&t?.preferredOutputLocation===void 0){w.push("gpu-buffer");continue}let D=typeof t?.preferredOutputLocation=="string"?t.preferredOutputLocation:t?.preferredOutputLocation?.[x]??"cpu",V=n.webnnIsGraphOutput;if(D==="cpu"&&V&&V(a,x)){w.push("ml-tensor-cpu-output");continue}if(D!=="cpu"&&D!=="cpu-pinned"&&D!=="gpu-buffer"&&D!=="ml-tensor")throw new Error(`Not supported preferred output location: ${D}.`);if(g&&D!=="gpu-buffer")throw new Error(`Not supported preferred output location: ${D}. Only 'gpu-buffer' location is supported when enableGraphCapture is true.`);w.push(D)}}let k=null;return w.some(T=>T==="gpu-buffer"||T==="ml-tensor"||T==="ml-tensor-cpu-output")&&(o=n._OrtCreateBinding(a),o===0&&Se("Can't create IO binding."),k={handle:o,outputPreferredLocations:w,outputPreferredLocationsEncoded:w.map(T=>T==="ml-tensor-cpu-output"?"ml-tensor":T).map(T=>Ud(T))}),mi.set(a,[a,d,h,k,g,!1]),[a,y,b,E,v]}catch(p){throw d.forEach(f=>n._OrtFree(f)),h.forEach(f=>n._OrtFree(f)),o!==0&&n._OrtReleaseBinding(o)!==0&&Se("Can't release IO binding."),a!==0&&n._OrtReleaseSession(a)!==0&&Se("Can't release session."),p}finally{n._free(r),s!==0&&n._OrtReleaseSessionOptions(s)!==0&&Se("Can't release session options."),u.forEach(p=>n._free(p)),n.unmountExternalData?.()}},Sc=e=>{let t=Ae(),r=mi.get(e);if(!r)throw new Error(`cannot release session. invalid session id: ${e}`);let[i,n,a,s,o]=r;s&&(o&&t._OrtClearBoundOutputs(s.handle)!==0&&Se("Can't clear bound outputs."),t._OrtReleaseBinding(s.handle)!==0&&Se("Can't release IO binding.")),t.jsepOnReleaseSession?.(e),t.webnnOnReleaseSession?.(e),t.webgpuOnReleaseSession?.(e),n.forEach(u=>t._OrtFree(u)),a.forEach(u=>t._OrtFree(u)),t._OrtReleaseSession(i)!==0&&Se("Can't release session."),mi.delete(e)},Ta=new Map,Xy=1,Wi=new Map,Tv=e=>{let t=Ae(),r=t._malloc(e.byteLength);if(r===0)throw new Error(`Can't create a LoRA adapter. failed to allocate a buffer of size ${e.byteLength}.`);try{t.HEAPU8.set(e,r);let i=t._OrtCreateLoraAdapter(r,e.byteLength);i===0&&Se("Can't create a LoRA adapter.");let n=Xy++;return Ta.set(n,i),n}finally{t._free(r)}},Sv=e=>{let t=Ae(),r=Ta.get(e);if(r===void 0)throw new Error(`cannot release LoRA adapter. invalid adapter id: ${e}`);if(Wi.has(e))throw new Error(`cannot release LoRA adapter. the adapter is used by a run in progress. adapter id: ${e}`);t._OrtReleaseLoraAdapter(r)!==0&&Se("Can't release LoRA adapter."),Ta.delete(e)},Md=async(e,t,r,i,n,a,s=!1)=>{if(!e){t.push(0);return}let o=Ae(),u=o.PTR_SIZE,d=e[0],h=e[1],p=e[3],f=p,g,y;if(d==="string"&&(p==="gpu-buffer"||p==="ml-tensor"))throw new Error("String tensor is not supported on GPU.");if(s&&p!=="gpu-buffer")throw new Error(`External buffer must be provided for input/output index ${a} when enableGraphCapture is true.`);if(p==="gpu-buffer"){let v=e[2].gpuBuffer;y=Xi(Ki(d),h);{let w=o.jsepRegisterBuffer;if(!w)throw new Error('Tensor location "gpu-buffer" is not supported without using WebGPU.');g=w(i,a,v,y)}}else if(p==="ml-tensor"){let v=e[2].mlTensor;y=Xi(Ki(d),h);let w=o.webnnRegisterMLTensor;if(!w)throw new Error('Tensor location "ml-tensor" is not supported without using WebNN.');g=w(i,v,Ki(d),h)}else{let v=e[2];if(Array.isArray(v)){y=u*v.length,g=o._malloc(y),r.push(g);for(let w=0;w<v.length;w++){if(typeof v[w]!="string")throw new TypeError(`tensor data at index ${w} is not a string`);o.setValue(g+w*u,fr(v[w],r),"*")}}else{let w=o.webnnIsGraphInput,k=o.webnnIsGraphOutput;if(d!=="string"&&w&&k){let T=o.UTF8ToString(n);if(w(i,T)||k(i,T)){let I=Ki(d);y=Xi(I,h),f="ml-tensor";let A=o.webnnCreateTemporaryTensor,O=o.webnnUploadTensor;if(!A||!O)throw new Error('Tensor location "ml-tensor" is not supported without using WebNN.');let x=await A(i,I,h);O(x,new Uint8Array(v.buffer,v.byteOffset,v.byteLength)),g=x}else y=v.byteLength,g=o._malloc(y),r.push(g),o.HEAPU8.set(new Uint8Array(v.buffer,v.byteOffset,y),g)}else y=v.byteLength,g=o._malloc(y),r.push(g),o.HEAPU8.set(new Uint8Array(v.buffer,v.byteOffset,y),g)}}let b=o.stackSave(),E=o.stackAlloc(4*h.length);try{h.forEach((w,k)=>o.setValue(E+k*u,w,u===4?"i32":"i64"));let v=o._OrtCreateTensor(Ki(d),g,y,E,h.length,Ud(f));v===0&&Se(`Can't create tensor for input/output. session=${i}, index=${a}.`),t.push(v)}finally{o.stackRestore(b)}},Ic=async(e,t,r,i,n,a,s=[])=>{let o=Ae(),u=o.PTR_SIZE,d=mi.get(e);if(!d)throw new Error(`cannot run inference. invalid session id: ${e}`);let h=d[0],p=d[1],f=d[2],g=d[3],y=d[4],b=d[5],E=[];if(s.length>0){if(g)throw new Error("LoRA adapters are not supported for a session that uses IO binding, e.g. when an output is preferred to be on GPU, or when the WebNN execution provider produces an output.");for(let ne of s){let R=Ta.get(ne);if(R===void 0)throw new Error(`cannot run inference. invalid LoRA adapter id: ${ne}`);E.push(R)}}let v=t.length,w=i.length,k=0,T=[],I=[],A=[],O=[],x=[],D=o.stackSave(),V=o.stackAlloc(v*u),te=o.stackAlloc(v*u),Y=o.stackAlloc(w*u),ie=o.stackAlloc(w*u);try{for(let P of s)Wi.set(P,(Wi.get(P)??0)+1);[k,T]=k3(a,E),Yi("wasm prepareInputOutputTensor");for(let P=0;P<v;P++)await Md(r[P],I,O,e,p[t[P]],t[P],y);for(let P=0;P<w;P++)await Md(n[P],A,O,e,f[i[P]],v+i[P],y);Zi("wasm prepareInputOutputTensor");for(let P=0;P<v;P++)o.setValue(V+P*u,I[P],"*"),o.setValue(te+P*u,p[t[P]],"*");for(let P=0;P<w;P++)o.setValue(Y+P*u,A[P],"*"),o.setValue(ie+P*u,f[i[P]],"*");if(g&&!b){let{handle:P,outputPreferredLocations:we,outputPreferredLocationsEncoded:oe}=g;if(p.length!==v)throw new Error(`input count from feeds (${v}) is expected to be always equal to model's input count (${p.length}).`);Yi("wasm bindInputsOutputs");for(let ce=0;ce<v;ce++){let L=t[ce];await o._OrtBindInput(P,p[L],I[ce])!==0&&Se(`Can't bind input[${ce}] for session=${e}.`)}for(let ce=0;ce<w;ce++){let L=i[ce];n[ce]?.[3]?(x.push(A[ce]),o._OrtBindOutput(P,f[L],A[ce],0)!==0&&Se(`Can't bind pre-allocated output[${ce}] for session=${e}.`)):o._OrtBindOutput(P,f[L],0,oe[L])!==0&&Se(`Can't bind output[${ce}] to ${we[ce]} for session=${e}.`)}Zi("wasm bindInputsOutputs"),mi.set(e,[h,p,f,g,y,!0])}o.jsepOnRunStart?.(h),o.webnnOnRunStart?.(h);let ne;g?ne=await o._OrtRunWithBinding(h,g.handle,w,Y,k):ne=await o._OrtRun(h,te,V,v,ie,w,Y,k),ne!==0&&Se("failed to call OrtRun().");let R=[],F=[];Yi("wasm ProcessOutputTensor");for(let P=0;P<w;P++){let we=Number(o.getValue(Y+P*u,"*"));if(we===A[P]||x.includes(A[P])){R.push(n[P]),we!==A[P]&&o._OrtReleaseTensor(we)!==0&&Se("Can't release tensor.");continue}let oe=o.stackSave(),ce=o.stackAlloc(4*u),L=!1,H,j=0;try{o._OrtGetTensorData(we,ce,ce+u,ce+2*u,ce+3*u)!==0&&Se(`Can't access output tensor data on index ${P}.`);let K=u===4?"i32":"i64",Pe=Number(o.getValue(ce,K));j=o.getValue(ce+u,"*");let tr=o.getValue(ce+u*2,"*"),yt=Number(o.getValue(ce+u*3,K)),tt=[];for(let Ye=0;Ye<yt;Ye++)tt.push(Number(o.getValue(tr+Ye*u,K)));o._OrtFree(tr)!==0&&Se("Can't free memory for tensor dims.");let rt=tt.reduce((Ye,Fe)=>Ye*Fe,1);H=Zr(Pe);let Jr=g?.outputPreferredLocations[i[P]];if(H==="string"){if(Jr==="gpu-buffer"||Jr==="ml-tensor")throw new Error("String tensor is not supported on GPU.");let Ye=[];for(let Fe=0;Fe<rt;Fe++){let Wt=o.getValue(j+Fe*u,"*"),gr=o.getValue(j+(Fe+1)*u,"*"),Ue=Fe===rt-1?void 0:gr-Wt;Ye.push(o.UTF8ToString(Wt,Ue))}R.push([H,tt,Ye,"cpu"])}else if(Jr==="gpu-buffer"&&rt>0){let Ye=o.jsepGetBuffer;if(!Ye)throw new Error('preferredLocation "gpu-buffer" is not supported without using WebGPU.');let Fe=Ye(j),Wt=Xi(Pe,rt);if(Wt===void 0||!lc(H))throw new Error(`Unsupported data type: ${H}`);L=!0,R.push([H,tt,{gpuBuffer:Fe,download:o.jsepCreateDownloader(Fe,Wt,H),dispose:()=>{o._OrtReleaseTensor(we)!==0&&Se("Can't release tensor.")}},"gpu-buffer"])}else if(Jr==="ml-tensor"&&rt>0){let Ye=o.webnnEnsureTensor,Fe=o.webnnIsGraphInputOutputTypeSupported;if(!Ye||!Fe)throw new Error('preferredLocation "ml-tensor" is not supported without using WebNN.');if(Xi(Pe,rt)===void 0||!dc(H))throw new Error(`Unsupported data type: ${H}`);if(!Fe(e,H,!1))throw new Error(`preferredLocation "ml-tensor" for ${H} output is not supported by current WebNN Context.`);let Wt=await Ye(e,j,Pe,tt,!1);L=!0,R.push([H,tt,{mlTensor:Wt,download:o.webnnCreateMLTensorDownloader(j,H),dispose:()=>{o.webnnReleaseTensorId(j),o._OrtReleaseTensor(we)}},"ml-tensor"])}else if(Jr==="ml-tensor-cpu-output"&&rt>0){let Ye=o.webnnCreateMLTensorDownloader(j,H)(),Fe=R.length;L=!0,F.push((async()=>{let Wt=[Fe,await Ye];return o.webnnReleaseTensorId(j),o._OrtReleaseTensor(we),Wt})()),R.push([H,tt,[],"cpu"])}else{let Ye=$o(H),Fe=new Ye(rt);new Uint8Array(Fe.buffer,Fe.byteOffset,Fe.byteLength).set(o.HEAPU8.subarray(j,j+Fe.byteLength)),R.push([H,tt,Fe,"cpu"])}}finally{o.stackRestore(oe),H==="string"&&j&&o._free(j),L||o._OrtReleaseTensor(we)}}g&&!y&&(o._OrtClearBoundOutputs(g.handle)!==0&&Se("Can't clear bound outputs."),mi.set(e,[h,p,f,g,y,!1]));for(let[P,we]of await Promise.all(F))R[P][2]=we;return Zi("wasm ProcessOutputTensor"),R}finally{o.webnnOnRunEnd?.(h),o.stackRestore(D),I.forEach(ne=>o._OrtReleaseTensor(ne)),A.forEach(ne=>o._OrtReleaseTensor(ne)),O.forEach(ne=>o._free(ne)),k!==0&&o._OrtReleaseRunOptions(k),T.forEach(ne=>o._free(ne));for(let ne of s){let R=Wi.get(ne)-1;R===0?Wi.delete(ne):Wi.set(ne,R)}}},Ac=e=>{let t=Ae(),r=mi.get(e);if(!r)throw new Error("invalid session id");let i=r[0],n=t._OrtEndProfiling(i);n===0&&Se("Can't get an profile file name."),t._OrtFree(n)},Cc=e=>{let t=[];for(let r of e){let i=r[2];!Array.isArray(i)&&"buffer"in i&&t.push(i.buffer)}return t}}),Rr,Qt,Bn,Sa,Ia,uo,Dd,lo,qi,ji,Yy,Av,Cv,Ov,Rv,zv,Bv,Nv,Mv,Dv,Oc=M(()=>{"use strict";Vt(),Iv(),tn(),sc(),cc(),Rr=()=>!!Le.wasm.proxy&&typeof document<"u",Bn=!1,Sa=!1,Ia=!1,lo=new Map,qi=(e,t)=>{let r=lo.get(e);r?r.push(t):lo.set(e,[t])},ji=()=>{if(Bn||!Sa||Ia||!Qt)throw new Error("worker not ready")},Yy=e=>{switch(e.data.type){case"init-wasm":Bn=!1,e.data.err?(Ia=!0,Dd[1](e.data.err)):(Sa=!0,Dd[0]()),uo&&(URL.revokeObjectURL(uo),uo=void 0);break;case"init-ep":case"copy-from":case"create":case"release":case"run":case"end-profiling":{let t=lo.get(e.data.type);e.data.err?t.shift()[1](e.data.err):t.shift()[0](e.data.out);break}default:}},Av=async()=>{if(!Sa){if(Bn)throw new Error("multiple calls to 'initWasm()' detected.");if(Ia)throw new Error("previous call to 'initWasm()' failed.");if(Bn=!0,Rr())return new Promise((e,t)=>{Qt?.terminate(),x3().then(([r,i])=>{try{Qt=i,Qt.onerror=a=>t(a),Qt.onmessage=Yy,Dd=[e,t];let n={type:"init-wasm",in:Le};!n.in.wasm.wasmPaths&&(r||Pd)&&(n.in.wasm.wasmPaths={wasm:new URL("ort-wasm-simd-threaded.jsep.wasm",mr.url).href}),Qt.postMessage(n),uo=r}catch(n){t(n)}},t)});try{await oc(Le.wasm),await Ec(Le),Sa=!0}catch(e){throw Ia=!0,e}finally{Bn=!1}}},Cv=async e=>{if(Rr())return ji(),new Promise((t,r)=>{qi("init-ep",[t,r]);let i={type:"init-ep",in:{epName:e,env:Le}};Qt.postMessage(i)});await kc(Le,e)},Ov=async e=>Rr()?(ji(),new Promise((t,r)=>{qi("copy-from",[t,r]);let i={type:"copy-from",in:{buffer:e}};Qt.postMessage(i,[e.buffer])})):vo(e),Rv=async(e,t)=>{if(Rr()){if(t?.preferredOutputLocation)throw new Error('session option "preferredOutputLocation" is not supported for proxy.');return ji(),new Promise((r,i)=>{qi("create",[r,i]);let n={type:"create",in:{model:e,options:{...t}}},a=[];e instanceof Uint8Array&&a.push(e.buffer),Qt.postMessage(n,a)})}else return Tc(e,t)},zv=async e=>{if(Rr())return ji(),new Promise((t,r)=>{qi("release",[t,r]);let i={type:"release",in:e};Qt.postMessage(i)});Sc(e)},Bv=async e=>{if(Rr())throw new Error("LoRA adapter is not supported for proxy.");let t=typeof e=="string"?await xo(e):e;return Tv(t)},Nv=async e=>{if(Rr())throw new Error("LoRA adapter is not supported for proxy.");Sv(e)},Mv=async(e,t,r,i,n,a,s)=>{if(Rr()){if(s.length>0)throw new Error("LoRA adapter is not supported for proxy.");if(r.some(o=>o[3]!=="cpu"))throw new Error("input tensor on GPU is not supported for proxy.");if(n.some(o=>o))throw new Error("pre-allocated output tensor is not supported for proxy.");return ji(),new Promise((o,u)=>{qi("run",[o,u]);let d=r,h={type:"run",in:{sessionId:e,inputIndices:t,inputs:d,outputIndices:i,options:a}};Qt.postMessage(h,Cc(d))})}else return Ic(e,t,r,i,n,a,s)},Dv=async e=>{if(Rr())return ji(),new Promise((t,r)=>{qi("end-profiling",[t,r]);let i={type:"end-profiling",in:e};Qt.postMessage(i)});Ac(e)}}),Rc,Lv=M(()=>{"use strict";Vt(),Oc(),Rc=class{async loadAdapter(e){er(),this.adapterId=await Bv(e),Ft()}async dispose(){return Nv(this.adapterId)}}}),Ld,Zy,Pv,G6=M(()=>{"use strict";Vt(),Lv(),Oc(),le(),ac(),cc(),Ld=(e,t)=>{switch(e.location){case"cpu":return[e.type,e.dims,e.data,"cpu"];case"gpu-buffer":return[e.type,e.dims,{gpuBuffer:e.gpuBuffer},"gpu-buffer"];case"ml-tensor":return[e.type,e.dims,{mlTensor:e.mlTensor},"ml-tensor"];default:throw new Error(`invalid data location: ${e.location} for ${t()}`)}},Zy=e=>{switch(e[3]){case"cpu":return new Jt(e[0],e[2],e[1]);case"gpu-buffer":{let t=e[0];if(!lc(t))throw new Error(`not supported data type: ${t} for deserializing GPU tensor`);let{gpuBuffer:r,download:i,dispose:n}=e[2];return Jt.fromGpuBuffer(r,{dataType:t,dims:e[1],download:i,dispose:n})}case"ml-tensor":{let t=e[0];if(!dc(t))throw new Error(`not supported data type: ${t} for deserializing MLTensor tensor`);let{mlTensor:r,download:i,dispose:n}=e[2];return Jt.fromMLTensor(r,{dataType:t,dims:e[1],download:i,dispose:n})}default:throw new Error(`invalid data location: ${e[3]}`)}},Pv=class{async fetchModelAndCopyToWasmMemory(e){return Ov(await xo(e))}async loadModel(e,t){er();let r;typeof e=="string"?r=await this.fetchModelAndCopyToWasmMemory(e):r=e,[this.sessionId,this.inputNames,this.outputNames,this.inputMetadata,this.outputMetadata]=await Rv(r,t),Ft()}async dispose(){return zv(this.sessionId)}async run(e,t,r,i=[]){er();let n=i.map(g=>{if(!(g instanceof Rc))throw new Error("LoRA adapter was not created by the WebAssembly backend.");return g.adapterId}),a=[],s=[];Object.entries(e).forEach(g=>{let y=g[0],b=g[1],E=this.inputNames.indexOf(y);if(E===-1)throw new Error(`invalid input '${y}'`);a.push(b),s.push(E)});let o=[],u=[];Object.entries(t).forEach(g=>{let y=g[0],b=g[1],E=this.outputNames.indexOf(y);if(E===-1)throw new Error(`invalid output '${y}'`);o.push(b),u.push(E)});let d=a.map((g,y)=>Ld(g,()=>`input "${this.inputNames[s[y]]}"`)),h=o.map((g,y)=>g?Ld(g,()=>`output "${this.outputNames[u[y]]}"`):null),p=await Mv(this.sessionId,s,d,u,h,r,n),f={};for(let g=0;g<p.length;g++)f[this.outputNames[u[g]]]=o[g]??Zy(p[g]);return Ft(),f}startProfiling(){}endProfiling(){Dv(this.sessionId)}}}),Uv,V6=M(()=>{"use strict";Uv=e=>{if(e?.epContextDataRead)throw new Error('session option "epContextDataRead" is not supported by ONNX Runtime Web')}}),Fv={};Pn(Fv,{OnnxruntimeWebAssemblyBackend:()=>Jd,initializeFlags:()=>Qd,wasmBackend:()=>Gv});var Qd,Jd,Gv,W6=M(()=>{"use strict";Vt(),Lv(),Oc(),G6(),V6(),Qd=()=>{(typeof Le.wasm.initTimeout!="number"||Le.wasm.initTimeout<0)&&(Le.wasm.initTimeout=0);let e=Le.wasm.simd;if(typeof e!="boolean"&&e!==void 0&&e!=="fixed"&&e!=="relaxed"&&(console.warn(`Property "env.wasm.simd" is set to unknown value "${e}". Reset it to \`false\` and ignore SIMD feature checking.`),Le.wasm.simd=!1),typeof Le.wasm.proxy!="boolean"&&(Le.wasm.proxy=!1),typeof Le.wasm.trace!="boolean"&&(Le.wasm.trace=!1),typeof Le.wasm.numThreads!="number"||!Number.isInteger(Le.wasm.numThreads)||Le.wasm.numThreads<=0)if(typeof self<"u"&&!self.crossOriginIsolated)Le.wasm.numThreads=1;else{let t=typeof navigator>"u"?TE("node:os").cpus().length:navigator.hardwareConcurrency;Le.wasm.numThreads=Math.min(4,Math.ceil((t||1)/2))}},Jd=class{async init(e){Qd(),await Av(),await Cv(e)}async createInferenceSessionHandler(e,t){Uv(t);let r=new Pv;return await r.loadModel(e,t),r}async createLoraAdapterHandler(e){let t=new Rc;return await t.loadAdapter(e),t}},Gv=new Jd});Vt();Vt();Vt();var q6="1.31.1";{let e=(W6(),za(Fv)).wasmBackend;Nn("webgpu",e,5),Nn("webnn",e,5),Nn("cpu",e,10),Nn("wasm",e,10)}Object.defineProperty(Le.versions,"web",{value:q6,enumerable:!0});var bt=256,zc=[123.675,116.28,103.53],Bc=[58.395,57.12,57.375];Le.wasm.wasmPaths="/web/vendor/ort/";Le.wasm.numThreads=typeof crossOriginIsolated<"u"&&crossOriginIsolated?Math.min(4,navigator.hardwareConcurrency||2):1;function H6(e,t,r,i,n){let a=[],s=[];for(let o=0;o<r;o++){let u=0,d=-1/0,h=0,p=-1/0;for(let f=0;f<i;f++){let g=e[o*i+f];g>d&&(d=g,u=f)}for(let f=0;f<n;f++){let g=t[o*n+f];g>p&&(p=g,h=f)}a.push([u/2/bt,h/2/bt]),s.push(Math.min(d,p))}return{pts:a,scores:s}}var Eo=class e{static async load(t,{onStatus:r}={}){let i=new Uint8Array(await(await fetch(t)).arrayBuffer()),n=null,a="",s=[];for(let u of["webgpu","wasm"])try{n=await bo.create(i,{executionProviders:[u],graphOptimizationLevel:"all"}),a=u==="webgpu"?"GPU (WebGPU)":"CPU (WASM)";break}catch(d){s.push(`${u}: ${d&&d.message?d.message:d}`),r&&r(`${u}: ${d&&d.message?d.message:d}`)}if(!n)throw new Error(`\u0394\u03B5\u03BD \u03BE\u03B5\u03BA\u03AF\u03BD\u03B7\u03C3\u03B5 \u03C4\u03BF \u03BC\u03BF\u03BD\u03C4\u03AD\u03BB\u03BF \u03C7\u03B5\u03C1\u03B9\u03BF\u03CD (${s.join(" | ")}).`);let o=new e(n,a);return await o.warmup(),o}constructor(t,r){this.session=t,this.backend=r,this.canvas=document.createElement("canvas"),this.canvas.width=this.canvas.height=bt,this.ctx=this.canvas.getContext("2d",{willReadFrequently:!0}),this.bgr=!1,this.cal={rgb:0,bgr:0,n:0},this.ms=0}async warmup(){this.ctx.fillStyle="#777",this.ctx.fillRect(0,0,bt,bt),await this.run(this.ctx.getImageData(0,0,bt,bt).data,!1)}tensor(t,r){let i=bt*bt,n=new Float32Array(3*i),[a,s,o]=r?[2,1,0]:[0,1,2];for(let u=0,d=0;u<i;u++,d+=4)n[u]=(t[d+a]-zc[0])/Bc[0],n[i+u]=(t[d+s]-zc[1])/Bc[1],n[2*i+u]=(t[d+o]-zc[2])/Bc[2];return new Jt("float32",n,[1,3,bt,bt])}async run(t,r){let i=performance.now(),n={[this.session.inputNames[0]]:this.tensor(t,r)},a=await this.session.run(n);this.ms=this.ms?this.ms*.8+(performance.now()-i)*.2:performance.now()-i;let s=this.session.outputNames,o=a[s[0]],u=a[s[1]],d=o.dims[1];return H6(o.data,u.data,d,o.dims[2],u.dims[2])}async refine(t,r){let i=t.videoWidth||t.width,n=t.videoHeight||t.height,a=(r.x0+r.x1)/2*i,s=(r.y0+r.y1)/2*n,o=Math.max((r.x1-r.x0)*i,(r.y1-r.y0)*n)*1.25,u=a-o/2,d=s-o/2;this.ctx.fillStyle="#000",this.ctx.fillRect(0,0,bt,bt),this.ctx.drawImage(t,u,d,o,o,0,0,bt,bt);let h=this.ctx.getImageData(0,0,bt,bt).data,p=await this.run(h,this.bgr);if(this.cal.n<10){let g=await this.run(h,!this.bgr),y=b=>b.scores.reduce((E,v)=>E+v,0)/b.scores.length;this.cal[this.bgr?"bgr":"rgb"]+=y(p),this.cal[this.bgr?"rgb":"bgr"]+=y(g),++this.cal.n===10&&(this.bgr=this.cal.bgr>this.cal.rgb)}let f=p.scores.reduce((g,y)=>g+y,0)/p.scores.length;return{lm:p.pts.map(([g,y])=>({x:(u+g*o)/i,y:(d+y*o)/n})),score:f}}};var K6="https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",X6=.38,Nc=384,Y6=.3,Vv=.6,Z6=()=>{try{return localStorage.getItem("sb_tracker")||"fused"}catch{return"fused"}};function Q6(e,t,r){if(!t||t.score<Y6||r==="mediapipe")return e;let i=o=>e.map((u,d)=>({x:o*t.lm[d].x+(1-o)*u.x,y:o*t.lm[d].y+(1-o)*u.y,z:u.z||0}));if(r==="rtm")return i(1);let n=ko(e),a=Math.hypot(n.x1-n.x0,n.y1-n.y0)||1e-6,s=0;for(let o=0;o<e.length;o++)s+=Math.hypot(e[o].x-t.lm[o].x,e[o].y-t.lm[o].y);return s/=e.length,s>.5*a?t.score>=Vv?i(1):e:i(.65)}async function Wv(e,{numHands:t=1,batch:r=!1,onStatus:i,mode:n}={}){let a=async(p,f)=>{let g=y=>({baseOptions:{modelAssetPath:K6,delegate:y},runningMode:p,numHands:f,minHandDetectionConfidence:.3,minHandPresenceConfidence:.3,minTrackingConfidence:.3});try{return await wt.createFromOptions(e,g("GPU"))}catch{return await wt.createFromOptions(e,g("CPU"))}},s=r?null:await a("VIDEO",t),o=await a("IMAGE",r?t:1),u=await a("IMAGE",1),d=null,h=n||Z6();if(h!=="mediapipe")try{(await fetch("/models/rtmpose_hand.onnx",{method:"HEAD"})).ok?d=await Eo.load("/models/rtmpose_hand.onnx",{onStatus:i}):i&&i("\u03A4\u03BF \u03BC\u03BF\u03BD\u03C4\u03AD\u03BB\u03BF RTMPose \u03BA\u03B1\u03C4\u03B5\u03B2\u03B1\u03AF\u03BD\u03B5\u03B9 \u03B1\u03BA\u03CC\u03BC\u03B1 \u03C3\u03C4\u03BF\u03BD server. \u0394\u03BF\u03BA\u03AF\u03BC\u03B1\u03C3\u03B5 \u03BE\u03B1\u03BD\u03AC \u03C3\u03B5 \u03BB\u03AF\u03B3\u03BF.")}catch(p){i&&i(`RTMPose: ${p.message}`)}return new Mc(s,o,u,{batch:r,numHands:t,rtm:d,mode:h})}var Na=class e{constructor(t=1.2,r=6,i=1){Object.assign(this,{minCutoff:t,beta:r,dCutoff:i,x:null,dx:0,t:0})}static alpha(t,r){return 1/(1+1/(2*Math.PI*t)/r)}filter(t,r){if(this.x===null)return this.x=t,this.t=r,t;let i=Math.max(.001,(r-this.t)/1e3);this.t=r;let n=(t-this.x)/i;this.dx+=e.alpha(this.dCutoff,i)*(n-this.dx);let a=this.minCutoff+this.beta*Math.abs(this.dx);return this.x+=e.alpha(a,i)*(t-this.x),this.x}};function ko(e){let t=1,r=1,i=0,n=0;for(let a of e)a.x<t&&(t=a.x),a.x>i&&(i=a.x),a.y<r&&(r=a.y),a.y>n&&(n=a.y);return{x0:t,y0:r,x1:i,y1:n}}function J6(e,t,r,i=.3){let n=(e.x0+e.x1)/2*t,a=(e.y0+e.y1)/2*r,s=Math.max((e.x1-e.x0)*t,(e.y1-e.y0)*r)*2;s=Math.min(Math.max(s,i*Math.min(t,r)),Math.min(t,r));let o=Math.min(Math.max(n-s/2,0),t-s),u=Math.min(Math.max(a-s/2,0),r-s);return{x0:o,y0:u,side:s}}function ek(e,t,r,i){return e.map(n=>({x:(t.x0+n.x*t.side)/r,y:(t.y0+n.y*t.side)/i,z:(n.z||0)*t.side/r}))}var Mc=class{constructor(t,r,i,{batch:n,numHands:a,rtm:s=null,mode:o="fused"}){Object.assign(this,{video:t,image:r,cropper:i,batch:n,numHands:a,rtm:s,mode:o}),this.deltas=[],this.parts=[],this.skip=0,this.canvas=document.createElement("canvas"),this.canvas.width=this.canvas.height=Nc,this.ctx=this.canvas.getContext("2d",{willReadFrequently:!0}),this.tracks=[],this.lastBox=null,this.lastAt=0,this.n=0,this.info={handSize:0,zoomed:!1,backend:s?s.backend:"",score:0,refined:!1}}zoomLook(t,r,i,n){let a=J6(n,r,i);this.ctx.drawImage(t,a.x0,a.y0,a.side,a.side,0,0,Nc,Nc);let s=this.cropper.detect(this.canvas),o=s.landmarks&&s.landmarks[0];return o?ek(o,a,r,i):null}async detect(t,r){let i=t.videoWidth||t.width,n=t.videoHeight||t.height,a=this.batch?r:performance.now(),o=((this.batch?this.image.detect(t):this.video.detectForVideo(t,r)).landmarks||[]).slice(),u=o.slice();this.info.zoomed=!1,this.info.refined=!1,o=o.map(p=>{let f=ko(p);if(this.info.handSize=Math.max(f.y1-f.y0,(f.x1-f.x0)*i/n),this.info.handSize>=X6)return p;let g=this.zoomLook(t,i,n,f);return g?(this.info.zoomed=!0,g):p});let d=o.slice(),h=null;if(o.length===0){let p=null;if(this.lastBox&&a-this.lastAt<700?p=this.lastBox:++this.n%3===0&&(p={x0:.25,y0:.25,x1:.75,y1:.75}),p){let f=this.zoomLook(t,i,n,p);if(f)o=[f],this.info.zoomed=!0;else if(this.rtm&&this.mode!=="mediapipe"&&this.lastBox&&p===this.lastBox){let g=await this.rtm.refine(t,p).catch(()=>null);g&&g.score>=Vv&&(h=g,o=[g.lm.map(y=>({...y,z:0}))],this.info.refined=!0,this.info.score=g.score)}}}if(this.parts=o.map((p,f)=>({mp:u[f]||d[f]||p,rtm:null,fused:p})),this.rtm&&this.mode!=="mediapipe"&&!h&&o.length){let f=!(!this.batch&&this.rtm.ms*o.length>80)||this.skip++%2===0,g=[];for(let y=0;y<o.length;y++){let b=o[y];if(f){let E=await this.rtm.refine(t,ko(b)).catch(()=>null);this.parts[y].rtm=E;let v=Q6(b,E,this.mode);this.deltas[y]=v.map((w,k)=>({x:w.x-b[k].x,y:w.y-b[k].y})),E&&(this.info.score=E.score,this.info.refined=v!==b),g.push(v)}else this.deltas[y]?(this.deltas[y]=this.deltas[y].map(E=>({x:E.x*.9,y:E.y*.9})),g.push(b.map((E,v)=>({x:E.x+this.deltas[y][v].x,y:E.y+this.deltas[y][v].y,z:E.z})))):g.push(b)}o=g,this.parts.forEach((y,b)=>y.fused=o[b])}return o.length&&(this.lastBox=ko(o[0]),this.lastAt=a),this.batch||(o=this.smooth(o,a)),{landmarks:o,parts:this.parts}}smooth(t,r){let i=[],n=this.tracks.filter(s=>r-s.at<400),a=t.map(s=>{let o=null,u=.2;for(let p of n){let f=Math.hypot(p.lm[0].x-s[0].x,p.lm[0].y-s[0].y);f<u&&(u=f,o=p)}let d=o||{filters:s.map(()=>[new Na,new Na,new Na])};o&&n.splice(n.indexOf(o),1);let h=s.map((p,f)=>({x:d.filters[f][0].filter(p.x,r),y:d.filters[f][1].filter(p.y,r),z:d.filters[f][2].filter(p.z||0,r)}));return d.lm=h,d.at=r,i.push(d),h});return this.tracks=i,a}};var tk=`
.pc-btn { background: var(--line, #262c35); color: var(--text, #e8ecf1); border: 0; padding: 8px 14px; border-radius: 8px; cursor: pointer; font: inherit; }
.pc-btn.on { background: var(--accent, #3fb68b); color: #062016; font-weight: 600; }
.pc-back { position: fixed; inset: 0; background: #000a; display: flex; align-items: center; justify-content: center; z-index: 50; padding: 16px; }
.pc-card { background: var(--panel, #161a20); color: var(--text, #e8ecf1); border-radius: 14px; max-width: 460px; width: 100%; padding: 20px; max-height: 94vh; overflow: auto; }
.pc-card h3 { margin: 0 0 10px; }
.pc-card ol { margin: 10px 0; padding-left: 20px; color: var(--muted, #8c97a6); font-size: 14px; }
.pc-card li { margin: 5px 0; }
.pc-qr { background: #fff; border-radius: 10px; padding: 8px; width: 230px; height: 230px; margin: 10px auto; display: block; }
.pc-url { word-break: break-all; font-size: 12px; color: var(--muted, #8c97a6); text-align: center; user-select: all; }
.pc-state { margin: 12px 0 4px; padding: 10px 12px; border-radius: 10px; background: var(--bg, #0b0d10); font-size: 14px; }
.pc-state.ok { color: var(--accent, #3fb68b); }
.pc-state.bad { color: #ff6b6b; }
.pc-row { display: flex; gap: 8px; justify-content: flex-end; margin-top: 12px; }
`,Dc=class{constructor({onStream:t,onState:r}){this.onStream=t,this.onState=r||(()=>{}),this.room=null,this.since=0,this.gen=null,this.pc=null,this.pendingIce=[],this.timer=null,this.alive=!1}async open(){if(this.alive)return this.info;let t=await fetch("/api/signal/new",{method:"POST"});if(!t.ok){let r=t.statusText;try{r=(await t.json()).detail||r}catch{}throw new Error(r)}return this.info=await t.json(),this.room=this.info.room,this.since=0,this.alive=!0,this.onState("waiting"),this.poll(),this.info}close(){this.alive=!1,clearTimeout(this.timer),this.pc?.close(),this.pc=null,this.room=null}async poll(){if(this.alive){try{let t=await fetch(`/api/signal/${this.room}/pc?since=${this.since}`);if(t.ok){let r=await t.json();this.since=r.next;for(let i of r.messages)await this.handle(i)}}catch{}this.timer=setTimeout(()=>this.poll(),400)}}send(t){return fetch(`/api/signal/${this.room}/phone`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(t)}).catch(()=>{})}async handle(t){t.type==="hello"?this.onState("page-open",t.ua):t.type==="bye"?(this.pc?.close(),this.pc=null,this.onState("closed")):t.type==="offer"?await this.answer(t):t.type==="ice"&&t.gen===this.gen&&(this.pc&&this.pc.remoteDescription?await this.pc.addIceCandidate(t.candidate).catch(()=>{}):this.pendingIce.push(t.candidate))}async answer(t){this.pc?.close(),this.gen=t.gen,this.pendingIce=[];let r=this.pc=new RTCPeerConnection({iceServers:[]}),i=t.gen;this.onState("connecting"),r.onicecandidate=a=>{a.candidate&&this.send({type:"ice",gen:i,candidate:a.candidate.toJSON()})},r.ontrack=a=>{try{a.receiver.jitterBufferTarget=0}catch{}this.onStream(a.streams[0]||new MediaStream([a.track]))},r.onconnectionstatechange=()=>{this.pc===r&&(r.connectionState==="connected"?this.onState("connected"):r.connectionState==="failed"?this.onState("failed"):r.connectionState==="disconnected"&&this.onState("disconnected"))},await r.setRemoteDescription({type:"offer",sdp:t.sdp});for(let a of this.pendingIce.splice(0))await r.addIceCandidate(a).catch(()=>{});let n=await r.createAnswer();await r.setLocalDescription(n),await this.send({type:"answer",gen:i,sdp:n.sdp})}},rk={waiting:["","\u03A0\u03B5\u03C1\u03B9\u03BC\u03AD\u03BD\u03B5\u03B9 \u03C4\u03BF \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC\u2026 \u03A3\u03BA\u03AC\u03BD\u03B1\u03C1\u03B5 \u03C4\u03BF QR."],"page-open":["","\u03A4\u03BF \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC \u03AC\u03BD\u03BF\u03B9\u03BE\u03B5 \u03C4\u03B7 \u03C3\u03B5\u03BB\u03AF\u03B4\u03B1 \u2713 \u03A0\u03AC\u03C4\u03B1 \xAB\u0388\u03BD\u03B1\u03C1\u03BE\u03B7 \u03BA\u03AC\u03BC\u03B5\u03C1\u03B1\u03C2\xBB \u03C3\u03C4\u03BF \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC."],connecting:["","\u03A3\u03CD\u03BD\u03B4\u03B5\u03C3\u03B7 \u03BC\u03B5 \u03C4\u03BF \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC\u2026"],connected:["ok","\u03A3\u03C5\u03BD\u03B4\u03AD\u03B8\u03B7\u03BA\u03B5 \u2713 \u0397 \u03B5\u03B9\u03BA\u03CC\u03BD\u03B1 \u03C4\u03BF\u03C5 \u03BA\u03B9\u03BD\u03B7\u03C4\u03BF\u03CD \u03C7\u03C1\u03B7\u03C3\u03B9\u03BC\u03BF\u03C0\u03BF\u03B9\u03B5\u03AF\u03C4\u03B1\u03B9 \u03C4\u03CE\u03C1\u03B1."],disconnected:["bad","\u0397 \u03C3\u03CD\u03BD\u03B4\u03B5\u03C3\u03B7 \u03B4\u03B9\u03B1\u03BA\u03CC\u03C0\u03B7\u03BA\u03B5. \u03A0\u03B5\u03C1\u03AF\u03BC\u03B5\u03BD\u03B5 \u03BB\u03AF\u03B3\u03BF \u03AE \u03C0\u03AC\u03C4\u03B1 \xAB\u0388\u03BD\u03B1\u03C1\u03BE\u03B7 \u03BA\u03AC\u03BC\u03B5\u03C1\u03B1\u03C2\xBB \u03BE\u03B1\u03BD\u03AC \u03C3\u03C4\u03BF \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC."],failed:["bad","\u0394\u03B5\u03BD \u03AD\u03B3\u03B9\u03BD\u03B5 \u03C3\u03CD\u03BD\u03B4\u03B5\u03C3\u03B7. \u0388\u03BB\u03B5\u03B3\u03BE\u03B5 \u03CC\u03C4\u03B9 PC \u03BA\u03B1\u03B9 \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC \u03B5\u03AF\u03BD\u03B1\u03B9 \u03C3\u03C4\u03BF \u03AF\u03B4\u03B9\u03BF Wi-Fi \u03BA\u03B1\u03B9 \u03CC\u03C4\u03B9 \u03C4\u03B1 Windows \u03B5\u03C0\u03B9\u03C4\u03C1\u03AD\u03C0\u03BF\u03C5\u03BD \u03C4\u03BF python \u03C3\u03C4\u03B1 \u0399\u03B4\u03B9\u03C9\u03C4\u03B9\u03BA\u03AC \u03B4\u03AF\u03BA\u03C4\u03C5\u03B1 (\u03B4\u03B5\u03C2 README)."],closed:["bad","\u03A4\u03BF \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC \u03C3\u03C4\u03B1\u03BC\u03AC\u03C4\u03B7\u03C3\u03B5 \u03C4\u03B7\u03BD \u03BA\u03AC\u03BC\u03B5\u03C1\u03B1."]};function qv(e,{onStream:t,label:r="\u{1F4F1} \u039A\u03B9\u03BD\u03B7\u03C4\u03CC \u03C9\u03C2 \u03BA\u03AC\u03BC\u03B5\u03C1\u03B1"}){if(!document.getElementById("pc-style")){let d=document.createElement("style");d.id="pc-style",d.textContent=tk,document.head.append(d)}let i=Object.assign(document.createElement("button"),{className:"pc-btn",textContent:r});e.append(i);let n=null,a=null,s=(d,h)=>{let[p,f]=rk[d]||["",d];a&&(a.className="pc-state "+p,a.textContent=f),d==="connected"?(i.className="pc-btn on",i.textContent="\u{1F4F1} \u039A\u03B9\u03BD\u03B7\u03C4\u03CC: \u03C3\u03C5\u03BD\u03B4\u03B5\u03B4\u03B5\u03BC\u03AD\u03BD\u03BF \u2713",setTimeout(()=>n&&u(),1200)):(d==="disconnected"||d==="failed"||d==="closed")&&(i.className="pc-btn",i.textContent=r)},o=new Dc({onStream:d=>{i.className="pc-btn on",t(d)},onState:s});function u(){n?.remove(),n=null,a=null}return i.onclick=async()=>{if(!n){n=document.createElement("div"),n.className="pc-back",n.onclick=d=>{d.target===n&&u()},n.innerHTML=`<div class="pc-card"><h3>\u{1F4F1} \u039A\u03B9\u03BD\u03B7\u03C4\u03CC \u03C9\u03C2 \u03BA\u03AC\u03BC\u03B5\u03C1\u03B1</h3>
      <ol><li>\u0392\u03AC\u03BB\u03B5 \u03C4\u03BF \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC \u03C3\u03C4\u03BF <b>\u03AF\u03B4\u03B9\u03BF Wi-Fi</b> \u03BC\u03B5 \u03C4\u03BF\u03BD \u03C5\u03C0\u03BF\u03BB\u03BF\u03B3\u03B9\u03C3\u03C4\u03AE.</li>
      <li>\u03A3\u03BA\u03AC\u03BD\u03B1\u03C1\u03B5 \u03C4\u03BF QR \u03BC\u03B5 \u03C4\u03B7\u03BD \u03BA\u03AC\u03BC\u03B5\u03C1\u03B1 \u03C4\u03BF\u03C5 \u03BA\u03B9\u03BD\u03B7\u03C4\u03BF\u03CD \u03BA\u03B1\u03B9 \u03AC\u03BD\u03BF\u03B9\u03BE\u03B5 \u03C4\u03BF\u03BD \u03C3\u03CD\u03BD\u03B4\u03B5\u03C3\u03BC\u03BF.</li>
      <li>\u0391\u03BD \u03B5\u03BC\u03C6\u03B1\u03BD\u03B9\u03C3\u03C4\u03B5\u03AF \u03C0\u03C1\u03BF\u03B5\u03B9\u03B4\u03BF\u03C0\u03BF\u03AF\u03B7\u03C3\u03B7 \u03B3\u03B9\u03B1 \u03C4\u03BF \u03C0\u03B9\u03C3\u03C4\u03BF\u03C0\u03BF\u03B9\u03B7\u03C4\u03B9\u03BA\u03CC, \u03C0\u03AC\u03C4\u03B1 <b>\u0393\u03B9\u03B1 \u03C0\u03C1\u03BF\u03C7\u03C9\u03C1\u03B7\u03BC\u03AD\u03BD\u03BF\u03C5\u03C2 \u2192 \u03A3\u03C5\u03BD\u03AD\u03C7\u03B5\u03B9\u03B1</b> (\u03B5\u03AF\u03BD\u03B1\u03B9 \u03BF \u03B4\u03B9\u03BA\u03CC\u03C2 \u03C3\u03BF\u03C5 \u03C5\u03C0\u03BF\u03BB\u03BF\u03B3\u03B9\u03C3\u03C4\u03AE\u03C2).</li>
      <li>\u03A0\u03AC\u03C4\u03B1 <b>\u0388\u03BD\u03B1\u03C1\u03BE\u03B7 \u03BA\u03AC\u03BC\u03B5\u03C1\u03B1\u03C2</b> \u03C3\u03C4\u03BF \u03BA\u03B9\u03BD\u03B7\u03C4\u03CC \u03BA\u03B1\u03B9 \u03C3\u03C4\u03AE\u03C1\u03B9\u03BE\u03AD \u03C4\u03BF \u03BF\u03C1\u03B9\u03B6\u03CC\u03BD\u03C4\u03B9\u03B1.</li></ol>
      <div id="pc-qrbox"></div><div class="pc-state" id="pc-state">\u0394\u03B7\u03BC\u03B9\u03BF\u03C5\u03C1\u03B3\u03AF\u03B1 \u03BA\u03C9\u03B4\u03B9\u03BA\u03BF\u03CD\u2026</div>
      <div class="pc-row"><button class="pc-btn" id="pc-close">\u039A\u03BB\u03B5\u03AF\u03C3\u03B9\u03BC\u03BF</button></div></div>`,document.body.append(n),n.querySelector("#pc-close").onclick=u,a=n.querySelector("#pc-state");try{let d=await o.open(),h=n.querySelector("#pc-qrbox");if(!h)return;let p=Object.assign(new Image,{className:"pc-qr",alt:"QR",src:`/api/qr.svg?text=${encodeURIComponent(d.url)}`}),f=Object.assign(document.createElement("div"),{className:"pc-url",textContent:d.url});if(h.append(p,f),d.urls.length>1){let g=Object.assign(document.createElement("div"),{className:"pc-url"});g.textContent="\u0391\u03BD \u03B4\u03B5\u03BD \u03B1\u03BD\u03BF\u03AF\u03B3\u03B5\u03B9, \u03B4\u03BF\u03BA\u03AF\u03BC\u03B1\u03C3\u03B5: "+d.urls.slice(1).join("  \xB7  "),h.append(g)}a&&s(o.pc?"connecting":"waiting")}catch(d){a&&(a.className="pc-state bad",a.textContent=`\u0394\u03B5\u03BD \u03BE\u03B5\u03BA\u03AF\u03BD\u03B7\u03C3\u03B5: ${d.message}`)}}},o}var et=e=>document.getElementById(e),ik=[[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[17,18],[18,19],[19,20],[0,17]],jv=[4,8,12,16,20],To={mp:"#ff5d5d",rtm:"#4da3ff",fused:"#3fb68b"},Fn,Hv=!1,Kv=0,be,Pc=()=>be={frames:0,mp:0,rtm:0,fused:0,scoreSum:0,scoreN:0,disSum:0,disN:0,ms:0,jit:{mp:[0,0],rtm:[0,0],fused:[0,0]},prev:{}};Pc();async function nk(){if(Fn)return;et("status").textContent="\u03A6\u03CC\u03C1\u03C4\u03C9\u03C3\u03B7 \u03BC\u03BF\u03BD\u03C4\u03AD\u03BB\u03C9\u03BD\u2026";let e=await Mr.forVisionTasks("/web/vendor/mediapipe-wasm");Fn=await Wv(e,{numHands:1,mode:"fused",onStatus:t=>et("status").textContent=t}),et("backend").textContent=Fn.rtm?`RTMPose \u03C4\u03C1\u03AD\u03C7\u03B5\u03B9 \u03C3\u03C4\u03BF: ${Fn.rtm.backend}`:"RTMPose \u0394\u0395\u039D \u03B5\u03AF\u03BD\u03B1\u03B9 \u03B4\u03B9\u03B1\u03B8\u03AD\u03C3\u03B9\u03BC\u03BF (\u03BC\u03BF\u03BD\u03C4\u03AD\u03BB\u03BF \u03B4\u03B5\u03BD \u03BA\u03B1\u03C4\u03AD\u03B2\u03B7\u03BA\u03B5). \u03A3\u03C5\u03B3\u03BA\u03C1\u03AF\u03BD\u03B5\u03C4\u03B1\u03B9 \u03BC\u03CC\u03BD\u03BF \u03C4\u03BF MediaPipe."}function Xv(e,t){return Math.hypot(e.x-t.x,e.y-t.y)}function Un(e,t,r){if(!t){be.prev[e]=null;return}be[e]++;let i=be.prev[e];if(i){let n=0;for(let a of jv)n+=Xv(t[a],i[a]);be.jit[e][0]+=n/jv.length/(r||1),be.jit[e][1]++}be.prev[e]=t}function ak(e,t){let r=et("overlay");r.width=t.videoWidth,r.height=t.videoHeight;let i=r.getContext("2d");i.clearRect(0,0,r.width,r.height);let n=e[0];if(n)for(let[a,s]of Object.entries(To)){let o=a==="rtm"?n.rtm&&n.rtm.lm:n[a];if(!(!o||!et("show_"+a).checked)){i.strokeStyle=s,i.fillStyle=s,i.lineWidth=a==="fused"?4:2;for(let[u,d]of ik)i.beginPath(),i.moveTo(o[u].x*r.width,o[u].y*r.height),i.lineTo(o[d].x*r.width,o[d].y*r.height),i.stroke();for(let u of o)i.beginPath(),i.arc(u.x*r.width,u.y*r.height,a==="fused"?4:3,0,7),i.fill()}}}function Uc(){let e=Math.max(1,be.frames),t=d=>`${Math.round(100*d/e)}%`,r=d=>be.jit[d][1]?(be.jit[d][0]/be.jit[d][1]).toFixed(3):"\u2013";et("stats").innerHTML=`<tr><th></th><th style="color:${To.mp}">MediaPipe</th><th style="color:${To.rtm}">RTMPose</th><th style="color:${To.fused}">\u03A3\u03CD\u03BD\u03B8\u03B5\u03C3\u03B7</th></tr><tr><td>\u039A\u03B1\u03C1\u03AD \u03BC\u03B5 \u03C7\u03AD\u03C1\u03B9</td><td>${t(be.mp)}</td><td>${t(be.rtm)}</td><td>${t(be.fused)}</td></tr><tr><td>\u03A4\u03C1\u03AD\u03BC\u03BF\u03C5\u03BB\u03BF \u03B4\u03B1\u03BA\u03C4\u03CD\u03BB\u03C9\u03BD (\u03BC\u03B9\u03BA\u03C1\u03CC\u03C4\u03B5\u03C1\u03BF = \u03BA\u03B1\u03BB\u03CD\u03C4\u03B5\u03C1\u03BF)</td><td>${r("mp")}</td><td>${r("rtm")}</td><td>${r("fused")}</td></tr>`;let i=be.scoreN?(be.scoreSum/be.scoreN).toFixed(2):"\u2013",n=be.disN?(100*be.disSum/be.disN).toFixed(1):"\u2013";et("extra").textContent=`\u039A\u03B1\u03C1\u03AD: ${be.frames} \xB7 \u03BC\u03AD\u03C3\u03B7 \u03B2\u03B5\u03B2\u03B1\u03B9\u03CC\u03C4\u03B7\u03C4\u03B1 RTMPose: ${i} \xB7 \u03BC\u03AD\u03C3\u03B7 \u03B1\u03C0\u03CC\u03BA\u03BB\u03B9\u03C3\u03B7 MediaPipe\u2194RTMPose: ${n}% \u03C4\u03BF\u03C5 \u03C7\u03B5\u03C1\u03B9\u03BF\u03CD \xB7 ${be.ms?Math.round(be.ms):"\u2013"} ms/\u03BA\u03B1\u03C1\u03AD`;let a=d=>be.jit[d][1]?be.jit[d][0]/be.jit[d][1]:0,s=a("mp"),o=a("rtm"),u="\u03A4\u03C1\u03AD\u03BE\u03B5 \u03AD\u03BD\u03B1 \u03B2\u03AF\u03BD\u03C4\u03B5\u03BF \u03AE \u03C4\u03B7\u03BD \u03BA\u03AC\u03BC\u03B5\u03C1\u03B1 \u03BC\u03B5 \u03C4\u03BF \u03C7\u03AD\u03C1\u03B9 \u03C3\u03BF\u03C5 \u03BD\u03B1 \u03BA\u03AC\u03BD\u03B5\u03B9 \u03BD\u03BF\u03AE\u03BC\u03B1\u03C4\u03B1 \u03B3\u03B9\u03B1 \u03BC\u03B5\u03C1\u03B9\u03BA\u03AC \u03B4\u03B5\u03C5\u03C4\u03B5\u03C1\u03CC\u03BB\u03B5\u03C0\u03C4\u03B1.";if(be.frames>40){let d=be.mp/e,h=be.rtm/e;Fn.rtm?h>d+.05?u="\u03A4\u03BF RTMPose \u03B2\u03C1\u03AF\u03C3\u03BA\u03B5\u03B9 \u03C4\u03BF \u03C7\u03AD\u03C1\u03B9 \u03C0\u03B9\u03BF \u03C3\u03C5\u03C7\u03BD\u03AC: \u03B7 \xAB\u03A3\u03CD\u03BD\u03B8\u03B5\u03C3\u03B7\xBB (\u03C0\u03C1\u03BF\u03B5\u03C0\u03B9\u03BB\u03BF\u03B3\u03AE) \u03AE \u03C4\u03BF \xABRTMPose\xBB \u03B1\u03BE\u03AF\u03B6\u03BF\u03C5\u03BD.":s&&o&&o<.8*s?u="\u03A4\u03BF RTMPose \u03C4\u03C1\u03AD\u03BC\u03B5\u03B9 \u03BB\u03B9\u03B3\u03CC\u03C4\u03B5\u03C1\u03BF \u03B1\u03C0\u03CC \u03C4\u03BF MediaPipe: \u03B4\u03BF\u03BA\u03AF\u03BC\u03B1\u03C3\u03B5 \xAB\u03A3\u03CD\u03BD\u03B8\u03B5\u03C3\u03B7\xBB \u03AE \xABRTMPose\xBB.":u="\u0394\u03B5\u03BD \u03C6\u03B1\u03AF\u03BD\u03B5\u03C4\u03B1\u03B9 \u03BC\u03B5\u03B3\u03AC\u03BB\u03B7 \u03B4\u03B9\u03B1\u03C6\u03BF\u03C1\u03AC \u03C3\u03B5 \u03B1\u03C5\u03C4\u03CC \u03C4\u03BF \u03B2\u03AF\u03BD\u03C4\u03B5\u03BF. \u039A\u03BF\u03AF\u03C4\u03B1 \u03C4\u03B1 \u03C7\u03C1\u03CE\u03BC\u03B1\u03C4\u03B1 \u03C3\u03C4\u03B7\u03BD \u03B5\u03B9\u03BA\u03CC\u03BD\u03B1: \u03C0\u03BF\u03B9\u03BF \u03B1\u03BA\u03BF\u03BB\u03BF\u03C5\u03B8\u03B5\u03AF \u03C4\u03B1 \u03B4\u03AC\u03C7\u03C4\u03C5\u03BB\u03B1 \u03C0\u03B9\u03BF \u03C3\u03C9\u03C3\u03C4\u03AC;":u="\u039C\u03CC\u03BD\u03BF \u03C4\u03BF MediaPipe \u03C4\u03C1\u03AD\u03C7\u03B5\u03B9. \u03A0\u03B5\u03C1\u03AF\u03BC\u03B5\u03BD\u03B5 \u03BD\u03B1 \u03BA\u03B1\u03C4\u03AD\u03B2\u03B5\u03B9 \u03C4\u03BF \u03BC\u03BF\u03BD\u03C4\u03AD\u03BB\u03BF \u03AE \u03B4\u03B5\u03C2 \u03C4\u03B7\u03BD \u03BF\u03B4\u03B7\u03B3\u03AF\u03B1 \u03C3\u03C4\u03BF README."}et("verdict").textContent=u}async function sk(){if(Hv)return;Hv=!0;let e=et("cam"),t=async()=>{if(!e.videoWidth||e.paused&&!e.srcObject){e.requestVideoFrameCallback(t);return}let r=performance.now();try{let i=Math.max(Kv+1,performance.now());Kv=i;let n=await Fn.detect(e,i),a=n.parts[0];if(be.frames++,a){let s=a.mp,o=Math.hypot(s[0].x-s[9].x,s[0].y-s[9].y)||1;if(Un("mp",a.mp,o),Un("rtm",a.rtm&&a.rtm.lm,o),Un("fused",a.fused,o),a.rtm){be.scoreSum+=a.rtm.score,be.scoreN++;let u=0;for(let d=0;d<21;d++)u+=Xv(a.mp[d],a.rtm.lm[d]);be.disSum+=u/21/o,be.disN++}}else Un("mp",null),Un("rtm",null),Un("fused",null);ak(n.parts,e),be.ms=be.ms?be.ms*.9+(performance.now()-r)*.1:performance.now()-r,be.frames%5===0&&Uc()}catch(i){et("status").textContent=`\u03A3\u03C6\u03AC\u03BB\u03BC\u03B1: ${i.message}`}e.requestVideoFrameCallback(t)};e.requestVideoFrameCallback(t)}async function Fc(e){await nk(),Pc();let t=et("cam");e(t),await t.play().catch(()=>{}),et("status").textContent="\u03A4\u03C1\u03AD\u03C7\u03B5\u03B9 \u03B7 \u03C3\u03CD\u03B3\u03BA\u03C1\u03B9\u03C3\u03B7\u2026",sk()}et("file").onchange=()=>{let e=et("file").files[0];e&&Fc(t=>{t.srcObject=null,t.src=URL.createObjectURL(e),t.loop=!0,t.muted=!0}).catch(t=>et("status").textContent=`\u03A3\u03C6\u03AC\u03BB\u03BC\u03B1: ${t.message}`)};et("camBtn").onclick=async()=>{try{let e=await navigator.mediaDevices.getUserMedia({video:{width:{ideal:1280},height:{ideal:720}},audio:!1});await Fc(t=>{t.src="",t.srcObject=e})}catch(e){et("status").textContent=`\u039A\u03AC\u03BC\u03B5\u03C1\u03B1: ${e.message}`}};qv(et("phoneHost"),{onStream:e=>Fc(t=>{t.src="",t.srcObject=e}).catch(t=>et("status").textContent=`\u03A3\u03C6\u03AC\u03BB\u03BC\u03B1: ${t.message}`)});et("reset").onclick=()=>{Pc(),Uc()};var Lc=et("mode");Lc.value=(()=>{try{return localStorage.getItem("sb_tracker")||"fused"}catch{return"fused"}})();Lc.onchange=()=>{try{localStorage.setItem("sb_tracker",Lc.value)}catch{}et("saved").textContent="\u0391\u03C0\u03BF\u03B8\u03B7\u03BA\u03B5\u03CD\u03C4\u03B7\u03BA\u03B5. \u0399\u03C3\u03C7\u03CD\u03B5\u03B9 \u03BC\u03CC\u03BB\u03B9\u03C2 \u03B1\u03BD\u03BF\u03AF\u03BE\u03B5\u03B9\u03C2 \u03BE\u03B1\u03BD\u03AC \u03C4\u03B9\u03C2 \u03AC\u03BB\u03BB\u03B5\u03C2 \u03C3\u03B5\u03BB\u03AF\u03B4\u03B5\u03C2."};Uc();})();
/*! Bundled license information:

onnxruntime-web/dist/ort.bundle.min.mjs:
  (*!
   * ONNX Runtime Web v1.31.1
   * Copyright (c) Microsoft Corporation. All rights reserved.
   * Licensed under the MIT License.
   *)

onnxruntime-web/dist/ort.bundle.min.mjs:
  (**
   * @license
   * Copyright 2021 Google LLC. All Rights Reserved.
   * Licensed under the Apache License, Version 2.0 (the "License");
   * you may not use this file except in compliance with the License.
   * You may obtain a copy of the License at
   *
   * http://www.apache.org/licenses/LICENSE-2.0
   *
   * Unless required by applicable law or agreed to in writing, software
   * distributed under the License is distributed on an "AS IS" BASIS,
   * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   * See the License for the specific language governing permissions and
   * limitations under the License.
   * =============================================================================
   *)
  (**
   * @license
   * Copyright 2020 Google LLC. All Rights Reserved.
   * Licensed under the Apache License, Version 2.0 (the "License");
   * you may not use this file except in compliance with the License.
   * You may obtain a copy of the License at
   *
   * http://www.apache.org/licenses/LICENSE-2.0
   *
   * Unless required by applicable law or agreed to in writing, software
   * distributed under the License is distributed on an "AS IS" BASIS,
   * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   * See the License for the specific language governing permissions and
   * limitations under the License.
   * =============================================================================
   *)
  (**
   * @license
   * Copyright 2019 Google LLC. All Rights Reserved.
   * Licensed under the Apache License, Version 2.0 (the "License");
   * you may not use this file except in compliance with the License.
   * You may obtain a copy of the License at
   *
   * http://www.apache.org/licenses/LICENSE-2.0
   *
   * Unless required by applicable law or agreed to in writing, software
   * distributed under the License is distributed on an "AS IS" BASIS,
   * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   * See the License for the specific language governing permissions and
   * limitations under the License.
   * =============================================================================
   *)
*/
