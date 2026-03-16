const Groq = require('groq-sdk');
const { v4: uuidv4 } = require('uuid');
require('dotenv').config();

const groq = new Groq({ apiKey: process.env.GROQ_API_KEY });

async function generateQuestions(chunkContent, documentId, chunkId) {
    const prompt = `
    Based on the following educational content, generate 3 quiz questions.
    One of each type: Multiple Choice (MCQ), True/False (TF), and Fill-in-the-blank (FIB).
    Assign a difficulty level from 1 (Easy) to 5 (Hard) for each question.
    Format the output as a JSON array of objects.
    Each object should have:
    - type: "mcq", "tf", or "fib"
    - question_text: The question
    - options: Array of 4 options (for MCQ only, otherwise null)
    - correct_answer: The correct answer
    - difficulty: Integer from 1 to 5

    Content:
    "${chunkContent}"

    Return ONLY the JSON array.
    `;

    try {
        const chatCompletion = await groq.chat.completions.create({
            messages: [
                {
                    role: "user",
                    content: prompt,
                },
            ],
            model: "llama-3.3-70b-versatile",
            response_format: { type: "json_object" } // Optional, but helps with structured output
        });

        const text = chatCompletion.choices[0].message.content;
        
        // Groq with json_object mode might return wrapping object { "questions": [...] } 
        // or just the array. Let's handle both.
        let questions;
        const parsed = JSON.parse(text);
        if (Array.isArray(parsed)) {
            questions = parsed;
        } else if (parsed.questions && Array.isArray(parsed.questions)) {
            questions = parsed.questions;
        } else {
            // Fallback to regex if parsing fails or structure is unexpected
            const jsonMatch = text.match(/\[[\s\S]*\]/);
            if (!jsonMatch) throw new Error("No JSON array found in Groq response");
            questions = JSON.parse(jsonMatch[0]);
        }
        
        return questions.map(q => ({
            id: uuidv4(),
            chunk_id: chunkId,
            document_id: documentId,
            ...q
        }));
    } catch (error) {
        console.error("Groq Generation Error:", error);
        return [];
    }
}

module.exports = {
    generateQuestions
};
