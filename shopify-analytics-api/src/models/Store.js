const { getDatabase } = require('../database/db');
const CryptoJS = require('crypto-js');

const ENCRYPTION_KEY = process.env.ENCRYPTION_KEY || 'default-key-change-in-production';


class Store {

    static async upsert(shopName, accessToken, scope) {
        const db = getDatabase();

        const encryptedToken = CryptoJS.AES.encrypt(accessToken, ENCRYPTION_KEY).toString();

        return new Promise((resolve, reject) => {
            db.run(
                `INSERT INTO stores (shop_name, access_token, scope, updated_at)
         VALUES (?, ?, ?, CURRENT_TIMESTAMP)
         ON CONFLICT(shop_name) 
         DO UPDATE SET access_token = ?, scope = ?, updated_at = CURRENT_TIMESTAMP`,
                [shopName, encryptedToken, scope, encryptedToken, scope],
                function (err) {
                    if (err) {
                        reject(err);
                    } else {
                        resolve({ id: this.lastID, shopName, scope });
                    }
                }
            );
        });
    }

    static async findByShopName(shopName) {
        const db = getDatabase();

        return new Promise((resolve, reject) => {
            db.get(
                'SELECT * FROM stores WHERE shop_name = ?',
                [shopName],
                (err, row) => {
                    if (err) {
                        reject(err);
                    } else if (!row) {
                        resolve(null);
                    } else {
                        try {
                            const decryptedToken = CryptoJS.AES.decrypt(row.access_token, ENCRYPTION_KEY).toString(CryptoJS.enc.Utf8);
                            resolve({
                                ...row,
                                access_token: decryptedToken
                            });
                        } catch (decryptErr) {
                            reject(new Error('Failed to decrypt access token'));
                        }
                    }
                }
            );
        });
    }


    static async findAll() {
        const db = getDatabase();

        return new Promise((resolve, reject) => {
            db.all('SELECT id, shop_name, scope, created_at, updated_at FROM stores', [], (err, rows) => {
                if (err) {
                    reject(err);
                } else {
                    resolve(rows);
                }
            });
        });
    }


    static async delete(shopName) {
        const db = getDatabase();

        return new Promise((resolve, reject) => {
            db.run('DELETE FROM stores WHERE shop_name = ?', [shopName], function (err) {
                if (err) {
                    reject(err);
                } else {
                    resolve({ deleted: this.changes > 0 });
                }
            });
        });
    }
}

module.exports = Store;
