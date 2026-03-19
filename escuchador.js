const { Client, LocalAuth } = require('whatsapp-web.js');
const { spawn } = require('child_process');

const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: { 
        args: ['--no-sandbox', '--disable-setuid-sandbox'] 
    }
});

client.on('ready', () => {
    console.log('\n?? F.R.I.D.A.Y. ONLINE en WhatsApp');
    console.log('Esperando órdenes desde tu celular...');
});

client.on('message', async msg => {
    const command = msg.body.toLowerCase();
    
    // Responde si el mensaje contiene "Jarvis" o "Friday"
    if (command.includes('jarvis') || command.includes('friday')) {
        console.log('?? Orden recibida:', msg.body);
        msg.reply('Ejecutando protocolos, señor...');

        // Lanzamos Python
        const pythonProcess = spawn('python', ['friday_agente.py', msg.body]);

        pythonProcess.stdout.on('data', (data) => {
            console.log('?? Respuesta IA: ' + data.toString());
        });

        pythonProcess.stderr.on('data', (data) => {
            console.log('?? Error en Python: ' + data.toString());
        });
    }
});

client.initialize();
