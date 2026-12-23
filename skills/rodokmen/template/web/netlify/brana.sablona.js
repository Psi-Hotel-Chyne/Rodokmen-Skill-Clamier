// Přihlašovací brána pro Netlify (Edge Function). Soubor edge-functions/brana.js z této šablony
// vyrábí tools/export_web.py – ručně neupravovat. Odpověď na rodinnou otázku tu není, jen otisky přijímaných odpovědí (SHA-256),
// z nichž jeden přihlašovací stránka uloží do cookie.
const HASHE = '{{HASH}}'.split(',');

export default async (request, context) => {
  const url = new URL(request.url);
  if (url.pathname === '/prihlaseni.html') return context.next();
  if (HASHE.includes(context.cookies.get('rodokmen'))) {
    const res = await context.next();
    res.headers.set('X-Robots-Tag', 'noindex, nofollow');
    return res;
  }
  const login = await fetch(new URL('/prihlaseni.html', url));
  return new Response(await login.text(), {
    status: 401,
    headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow' },
  });
};

export const config = { path: '/*' };
