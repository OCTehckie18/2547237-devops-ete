const test = require('node:test');
const assert = require('node:assert');
const http = require('node:http');
const app = require('../server');

test('GET /health returns ok', async () => {
  const server = app.listen(0);
  const { port } = server.address();
  const body = await new Promise((resolve, reject) => {
    http.get(`http://127.0.0.1:${port}/health`, r => {
      let d = ''; r.on('data', c => d += c); r.on('end', () => resolve(d));
    }).on('error', reject);
  });
  server.close();
  assert.deepStrictEqual(JSON.parse(body), { status: 'ok' });
});
