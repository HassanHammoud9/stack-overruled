import { readFileSync, writeFileSync } from 'node:fs';

const FILE = new URL('../data/members.json', import.meta.url);
const THIRTY_DAYS = 30 * 24 * 60 * 60;

const members = JSON.parse(readFileSync(FILE, 'utf8'));
const kept = members.filter((member) => Date.now() - Date.parse(member.lastSeen) < THIRTY_DAYS);

writeFileSync(FILE, JSON.stringify(kept, null, 2));
console.log(`kept ${kept.length} of ${members.length}`);
