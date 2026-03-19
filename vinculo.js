const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');

const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: {
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    }
});

client.on('qr', (qr) => {
    console.log('\n--- ESCANEA ESTO CON TU WHATSAPP ---');
    qrcode.generate(qr, {small: true});
});

client.on('ready', () => {
    console.log('\n? ¡SISTEMA VINCULADO! La sesión se guardó en .wwebjs_auth');
    console.log('Ya puedes cerrar este proceso con Ctrl+C.');
    process.exit();
});

client.on('auth_failure', msg => {
    console.error('? Error de autenticación:', msg);
});

client.initialize();
