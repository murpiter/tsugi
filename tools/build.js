// Prepares site/ for hosting: compiles the course, lists files for offline use and stamps the service worker.
// Usage: node tools/build.js            (set SITE_URL=https://example.org/tsugi/ to write link previews)
const fs = require('fs'), path = require('path'), crypto = require('crypto'), { execFileSync } = require('child_process');
const root = path.join(__dirname, '..', 'site'), file = f => path.join(root, f);
execFileSync('node', [path.join(__dirname, 'build_course.js')], { stdio: 'inherit' });

const SHARE = /<!-- share -->[\s\S]*?<!-- \/share -->/;
if (process.env.SITE_URL) {
  const base = process.env.SITE_URL.replace(/\/?$/, '/'), html = fs.readFileSync(file('index.html'), 'utf8');
  const tags = { 'og:type': 'website', 'og:locale': 'ru_RU', 'og:title': 'Tsugi: японские слова с нуля', 'og:description': 'Только ромадзи, озвучка и нарисованный тушью путь по Японии. Бесплатно.', 'og:url': base, 'og:image': base + 'img/share.jpg', 'og:image:width': 1200, 'og:image:height': 630 };
  fs.writeFileSync(file('index.html'), html.replace(SHARE, `<!-- share -->\n${Object.entries(tags).map(([k, v]) => `<meta property="${k}" content="${v}">`).join('\n')}\n<meta name="twitter:card" content="summary_large_image">\n<!-- /share -->`));
}

const walk = d => fs.readdirSync(file(d), { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.posix.join(d, e.name)) : [path.posix.join(d, e.name)]);
const all = walk('.').filter(f => !['sw.js', 'files.json', 'img/share.jpg'].includes(f)).sort();
const hash = f => crypto.createHash('sha256').update(fs.readFileSync(file(f))).digest('hex').slice(0, 10);
const always = /^img\/(paper|swatch|node-|bowl-)/; // pictures no screen can do without
const media = all.filter(f => /^(img|audio)\/.*\.(webp|mp3|jpg)$/.test(f) && !always.test(f)), shell = all.filter(f => !media.includes(f));
const sw = fs.readFileSync(path.join(__dirname, 'sw.template.js'), 'utf8'), version = crypto.createHash('sha256').update(sw + shell.map(hash).join()).digest('hex').slice(0, 10);
fs.writeFileSync(file('files.json'), JSON.stringify(media));
fs.writeFileSync(file('sw.js'), sw.replace('__VERSION__', version).replace('__SHELL__', JSON.stringify(['', ...shell])).replace('__MEDIA__', JSON.stringify(Object.fromEntries(media.map(f => [f, hash(f)])))));
console.log(`shell ${shell.length} files, media ${media.length} files, ${Math.round(media.reduce((t, f) => t + fs.statSync(file(f)).size, 0) / 1e6)} MB, version ${version}`);
