const fs = require('fs');
const pdf = require('pdf-parse');
const { v4: uuidv4 } = require('uuid');

async function extractTextFromPDF(filePath) {
    const dataBuffer = fs.readFileSync(filePath);
    const data = await new pdf.PDFParse(dataBuffer);
    return data.text || "";
}

function cleanText(text) {
    // Basic cleaning: remove multiple spaces, newlines, etc.
    return text.replace(/\s+/g, ' ').trim();
}

function chunkText(text, chunkSize = 1000) {
    const words = text.split(' ');
    const chunks = [];
    let currentChunk = [];
    let currentLength = 0;

    for (const word of words) {
        currentChunk.push(word);
        currentLength += word.length + 1; // +1 for the space

        if (currentLength >= chunkSize) {
            chunks.push(currentChunk.join(' '));
            currentChunk = [];
            currentLength = 0;
        }
    }

    if (currentChunk.length > 0) {
        chunks.push(currentChunk.join(' '));
    }

    return chunks;
}

module.exports = {
    extractTextFromPDF,
    cleanText,
    chunkText
};
