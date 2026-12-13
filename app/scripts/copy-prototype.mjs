import { access, copyFile, mkdir } from 'node:fs/promises';
import { constants } from 'node:fs';

// Publish the Lab 5 source with the app. Full-repo checkouts copy from
// 02-design/prototype. Hosts that build only app/ use the identical files
// stored in app/prototype/.
const files = ['index.html', 'script.js', 'styles.css'];
const repoSource = new URL('../../02-design/prototype/', import.meta.url);
const appSource = new URL('../prototype/', import.meta.url);
const target = new URL('../public/prototype/', import.meta.url);

async function readable(url) {
  try {
    await access(url, constants.R_OK);
    return true;
  } catch {
    return false;
  }
}

const source = (await readable(new URL('index.html', repoSource)))
  ? repoSource
  : (await readable(new URL('index.html', appSource)))
    ? appSource
    : null;

if (!source) {
  throw new Error('Lab 5 prototype files are missing. Expected 02-design/prototype or app/prototype.');
}

await mkdir(target, { recursive: true });
await Promise.all(files.map(name =>
  copyFile(new URL(name, source), new URL(name, target))));
