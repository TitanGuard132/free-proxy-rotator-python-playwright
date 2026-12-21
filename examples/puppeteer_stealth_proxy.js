/**
 * Puppeteer + Webshare Free Rotating Proxy Example (v1.1.0)
 * Claim 10 FREE high-speed proxies (1 GB/mo, no credit card):
 * https://www.webshare.io/?referral_code=dwphcnxprp56
 *
 * Run: npm install puppeteer && WEBSHARE_PROXY_USER=xxx WEBSHARE_PROXY_PASS=yyy node examples/puppeteer_stealth_proxy.js
 */
import puppeteer from "puppeteer";

const username = process.env.WEBSHARE_PROXY_USER;
const password = process.env.WEBSHARE_PROXY_PASS;

if (!username || !password) {
  console.error(
    "Missing WEBSHARE_PROXY_USER / WEBSHARE_PROXY_PASS. Claim 10 FREE proxies (no card): https://www.webshare.io/?referral_code=dwphcnxprp56"
  );
  process.exit(1);
}

const browser = await puppeteer.launch({
  headless: "new",
  args: ["--proxy-server=http://p.webshare.io:80", "--no-sandbox"],
});

try {
  const page = await browser.newPage();
  await page.authenticate({ username, password });
  await page.goto("https://ipv4.webshare.io/", { waitUntil: "networkidle2", timeout: 25000 });
  const ip = await page.evaluate(() => document.body.innerText.trim());
  console.log("Verified Rotated Webshare IP:", ip);
} finally {
  await browser.close();
}
