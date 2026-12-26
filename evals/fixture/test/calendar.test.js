import test from 'node:test';
import assert from 'node:assert/strict';
import { addDays, spineLabel } from '../src/lib/calendar.js';

test('spineLabel prints weekday, day and month', () => {
  assert.equal(spineLabel(new Date('2026-02-03T12:00:00Z')), 'Tue 3 Feb');
});

test('addDays moves forward', () => {
  assert.equal(addDays(new Date('2026-02-03T00:00:00Z'), 2).toISOString(), '2026-02-05T00:00:00.000Z');
});
