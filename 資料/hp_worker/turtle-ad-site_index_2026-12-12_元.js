// src/index.js
var TO_ORIGIN = ["/kazoku-14da1f79", "/diet-ec5269f1", "/.well-known/"];
var index_default = {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "turtle-ad.com" || url.hostname === "www.turtle-ad.com" && url.protocol === "http:") {
      url.hostname = "www.turtle-ad.com";
      url.protocol = "https:";
      return Response.redirect(url.toString(), 301);
    }
    if (url.hostname === "www.turtle-ad.com" && TO_ORIGIN.some((p) => url.pathname.startsWith(p))) {
      return fetch(request);
    }
    return env.ASSETS.fetch(request);
  }
};
export {
  index_default as default
};
