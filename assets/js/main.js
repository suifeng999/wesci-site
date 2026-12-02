/* WESCI 一期 MVP 前端脚本。三类咨询统一发往唯一官方邮箱，主题中保留类型标签。 */
(function () {
  "use strict";

  var script = document.querySelector("script[src*='main.js']");
  var OFFICIAL_EMAIL = (script && script.getAttribute("data-email")) || "secretariat@wesci.world";

  var CONFIG = {
    // 三类咨询收件地址统一为秘书处官方邮箱
    emails: {
      general: OFFICIAL_EMAIL,
      member: OFFICIAL_EMAIL,
      partner: OFFICIAL_EMAIL
    }
  };

  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  var form = document.getElementById("inquiry-form");
  if (!form) return;

  var okText = script ? script.getAttribute("data-form-status") : "";
  var errText = script ? script.getAttribute("data-form-error") : "";
  var status = document.getElementById("form-status");

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var data = new FormData(form);
    var name = String(data.get("name") || "").trim();
    var email = String(data.get("email") || "").trim();
    var org = String(data.get("org") || "").trim();
    var type = String(data.get("type") || "");
    var message = String(data.get("message") || "").trim();
    var validEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

    if (!name || !validEmail || !message || !CONFIG.emails[type]) {
      status.textContent = errText;
      status.className = "form-status error";
      return;
    }

    var subject = "[WESCI] " + type + " inquiry - " + name;
    var body = [
      "Name: " + name,
      "Email: " + email,
      "Organization: " + (org || "-"),
      "Inquiry type: " + type,
      "",
      message
    ].join("\n");

    status.textContent = okText;
    status.className = "form-status";
    window.location.href = "mailto:" + CONFIG.emails[type] +
      "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(body);
  });
})();
