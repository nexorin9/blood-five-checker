#!/usr/bin/env node

/**
 * Blood Five Checker - CLI Entry Point
 * Transpiled from TypeScript
 */

const { spawn } = require('child_process');
const path = require('path');

const cliPath = path.join(__dirname, 'cli.js');

const child = spawn(cliPath, process.argv.slice(2), {
  stdio: 'inherit',
  cwd: process.cwd()
});

child.on('exit', (code) => {
  process.exit(code);
});