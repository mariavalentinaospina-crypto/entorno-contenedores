const express = require('express');
const { Pool } = require('pg');

const app = express();
const pool = new Pool({ connectionTimeoutMillis: 3000 });

app.get('/estado', async (_req, res) => {
  try {
    const { rows } = await pool.query(
      'SELECT current_database() AS base, now() AS hora'
    );
    res.json({ api: 'OK', postgres: 'OK', ...rows[0] });
  } catch (error) {
    console.error(error.message);
    res.status(503).json({ api: 'OK', postgres: 'No disponible' });
  }
});

app.listen(3000, '0.0.0.0');
