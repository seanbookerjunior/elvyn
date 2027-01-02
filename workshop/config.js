// ONE place to change the workshop date. Every page reads this file.
// Runs every 2 weeks on Saturdays at 1 PM Eastern. Move `next` forward after each one.
window.WS = {
  start: "2027-01-23T13:00:00-05:00",   // Sat Jan 23, 1:00 PM ET
  minutes: 60,                          // teaching + offer; Q&A runs after
  dayLong: "Saturday, January 23",
  dayShort: "Saturday",
  times: "1:00 PM ET / 10:00 AM PT / 6:00 PM GMT",
  upcoming: ["Sat Jan 23", "Sat Feb 6", "Sat Feb 20"],
  vipPrice: "$27",
  vipSession: "Saturday, January 30 at 1:00 PM ET",  // VIP group breakdown, 1 week after
  vipPay: "",                           // TODO: Stripe payment link for the $27 VIP ticket
  skool: "https://www.skool.com/elvyn-dating-lab-2700",
  apply: "/#apply"
};
(function () {
  var W = window.WS;
  function fill() {
    var map = { "ws-day": W.dayLong, "ws-dayshort": W.dayShort, "ws-times": W.times, "ws-min": W.minutes, "ws-next": W.upcoming.join(" · "), "ws-vip": W.vipPrice, "ws-vipsession": W.vipSession };
    Object.keys(map).forEach(function (k) {
      document.querySelectorAll("." + k).forEach(function (el) { el.textContent = map[k]; });
    });
    document.querySelectorAll("[data-href=skool]").forEach(function (a) { a.href = W.skool; });
    document.querySelectorAll("[data-href=apply]").forEach(function (a) { a.href = W.apply; });
    var cd = document.querySelectorAll("[data-countdown]");
    if (!cd.length) return;
    var end = new Date(W.start).getTime();
    function tick() {
      var s = Math.max(0, Math.floor((end - Date.now()) / 1000));
      var parts = [Math.floor(s / 86400), Math.floor(s % 86400 / 3600), Math.floor(s % 3600 / 60), s % 60];
      cd.forEach(function (box) {
        box.querySelectorAll("b").forEach(function (b, i) { b.textContent = String(parts[i]).padStart(2, "0"); });
      });
    }
    tick(); setInterval(tick, 1000);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fill); else fill();
})();
