const sqlite3 = require('sqlite3').verbose();
const path = require('path');
const fs = require('fs');

const DB_PATH = process.env.DATABASE_PATH || './data/shopify_analytics.db';

let db = null;

function initializeDatabase() {
    return new Promise((resolve, reject) => {
        const dbDir = path.dirname(DB_PATH);
        if (!fs.existsSync(dbDir)) {
            fs.mkdirSync(dbDir, { recursive: true });
        }

        db = new sqlite3.Database(DB_PATH, (err) => {
            if (err) {
                console.error('Error opening database:', err);
                reject(err);
                return;
            }

            console.log('📦 Connected to SQLite database');

            db.run(`
        CREATE TABLE IF NOT EXISTS stores (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          shop_name TEXT UNIQUE NOT NULL,
          access_token TEXT NOT NULL,
          scope TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
      `, (err) => {
                if (err) {
                    console.error('Error creating stores table:', err);
                    reject(err);
                    return;
                }
            });

            db.run(`
        CREATE TABLE IF NOT EXISTS question_logs (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          shop_name TEXT NOT NULL,
          question TEXT NOT NULL,
          answer TEXT,
          confidence TEXT,
          query_used TEXT,
          data_source TEXT,
          response_time_ms INTEGER,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (shop_name) REFERENCES stores(shop_name)
        )
      `, (err) => {
                if (err) {
                    console.error('Error creating question_logs table:', err);
                    reject(err);
                    return;
                }

                console.log('✅ Database tables initialized');
                resolve();
            });
        });
    });
}


function getDatabase() {
    if (!db) {
        throw new Error('Database not initialized. Call initializeDatabase() first.');
    }
    return db;
}


function closeDatabase() {
    return new Promise((resolve, reject) => {
        if (db) {
            db.close((err) => {
                if (err) {
                    reject(err);
                } else {
                    console.log('Database connection closed');
                    resolve();
                }
            });
        } else {
            resolve();
        }
    });
}

module.exports = {
    initializeDatabase,
    getDatabase,
    closeDatabase
};
