const { getDatabase } = require('../database/db');


class QuestionLog {

    static async create(logData) {
        const db = getDatabase();
        const {
            shopName,
            question,
            answer,
            confidence,
            queryUsed,
            dataSource,
            responseTimeMs
        } = logData;

        return new Promise((resolve, reject) => {
            db.run(
                `INSERT INTO question_logs 
         (shop_name, question, answer, confidence, query_used, data_source, response_time_ms)
         VALUES (?, ?, ?, ?, ?, ?, ?)`,
                [shopName, question, answer, confidence, queryUsed, dataSource, responseTimeMs],
                function (err) {
                    if (err) {
                        reject(err);
                    } else {
                        resolve({ id: this.lastID, ...logData });
                    }
                }
            );
        });
    }


    static async findByShopName(shopName, limit = 10) {
        const db = getDatabase();

        return new Promise((resolve, reject) => {
            db.all(
                `SELECT * FROM question_logs 
         WHERE shop_name = ? 
         ORDER BY created_at DESC 
         LIMIT ?`,
                [shopName, limit],
                (err, rows) => {
                    if (err) {
                        reject(err);
                    } else {
                        resolve(rows);
                    }
                }
            );
        });
    }


    static async findAll(limit = 50) {
        const db = getDatabase();

        return new Promise((resolve, reject) => {
            db.all(
                'SELECT * FROM question_logs ORDER BY created_at DESC LIMIT ?',
                [limit],
                (err, rows) => {
                    if (err) {
                        reject(err);
                    } else {
                        resolve(rows);
                    }
                }
            );
        });
    }
}

module.exports = QuestionLog;
