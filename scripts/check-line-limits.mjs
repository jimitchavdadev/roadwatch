import fs from 'node:fs';
import path from 'node:path';

const MAX_LINES = 200;
const EXTENSIONS = new Set([
  '.py', '.ts', '.tsx', '.js', '.jsx', '.mjs', '.vue', '.css', '.sql', '.yml', '.yaml',
]);
const IGNORE_DIRS = new Set([
  '.venv', 'venv', 'node_modules', 'dist', 'coverage', '.git', '__pycache__', '.pytest_cache',
]);
const IGNORE_FILES = new Set(['package-lock.json']);

function walk(dir, violations = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (IGNORE_DIRS.has(entry.name)) continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full, violations);
    else if (EXTENSIONS.has(path.extname(entry.name)) && !IGNORE_FILES.has(entry.name)) {
      const lines = fs.readFileSync(full, 'utf8').split('\n').length;
      if (lines > MAX_LINES) violations.push({ file: path.relative(process.cwd(), full), lines });
    }
  }
  return violations;
}

const violations = walk(process.cwd());
if (violations.length > 0) {
  console.error(`Line limit (> ${MAX_LINES}) exceeded:`);
  for (const v of violations) console.error(`  ${v.file}: ${v.lines} lines`);
  process.exit(1);
}
console.log(`All source/config files are within ${MAX_LINES} lines.`);
