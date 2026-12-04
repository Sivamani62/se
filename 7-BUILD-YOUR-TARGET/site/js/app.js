/*! Meridian web app v2.3.1 built by svc-ci on pipeline #4287 */
(function(){"use strict";var t={apiBase:"/api/v2",cdnBase:"/cdn",theme:"light"};
function e(t){return fetch(t.url,{method:t.method||"GET",headers:{"X-Client":"meridian-web/2.3.1"}}).then(function(t){return t.json()})}
function n(){var n=document.querySelector("nav");if(n){var r=n.querySelectorAll("a");r.forEach(function(t){t.addEventListener("mouseenter",function(){t.style.opacity="0.8"});t.addEventListener("mouseleave",function(){t.style.opacity="1"})})}}
function r(){e({url:t.apiBase+"/public/hours"}).then(function(t){}).catch(function(){})}
document.addEventListener("DOMContentLoaded",function(){n();r()});
//# sourceMappingURL=/js/app.js.map
})();
