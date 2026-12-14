const express = require('express');
const mongoose = require('mongoose');

const app = express();
const PORT = process.env.PORT || 3000;
const MONGO_URL = process.env.MONGO_URL || 'mongodb://localhost:27017/visits';

const Visit = mongoose.model('Visit', new mongoose.Schema({ at: { type: Date, default: Date.now } }));

app.get('/', async (req, res) => {
  let count = 'unavailable';
  try {
    await Visit.create({});
    count = await Visit.countDocuments();
  } catch (e) { /* DB not reachable */ }
  res.send(`<h1>Hello from Node.js + MongoDB!</h1><p>Total visits: ${count}</p>`);
});

app.get('/version', (req, res) => res.json({ version: '1.0' }));

app.get('/health', (req, res) => res.json({ status: 'ok' }));

if (require.main === module) {
  mongoose.connect(MONGO_URL).then(() => console.log('MongoDB connected')).catch(e => console.error('Mongo error', e.message));
  app.listen(PORT, () => console.log(`App listening on port ${PORT}`));
}

module.exports = app;
