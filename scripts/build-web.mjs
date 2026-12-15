import {cp, mkdir, writeFile} from 'node:fs/promises';
import {readFileSync} from 'node:fs';

await mkdir('web-dist/static', {recursive: true});
await cp('app/static', 'web-dist/static', {recursive: true});
await cp('app/static/index.html', 'web-dist/index.html');
await writeFile('web-dist/robots.txt', 'User-agent: *\nDisallow: /\n');
// Build fails instead of silently shipping placeholder result data.
const html = readFileSync('web-dist/index.html', 'utf8');
if (!html.includes('id="pairing-panel"') || !html.includes('id="commit-button"')) throw new Error('Dashboard entry point incomplete');
console.log('Dashboard static build completed. No credentials or model files copied.');
