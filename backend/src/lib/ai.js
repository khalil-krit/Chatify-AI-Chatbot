import Groq from "groq-sdk";
import { ENV } from "./env.js";

const groq = new Groq({ apiKey: ENV.GROQ_API_KEY });

export const generateAIResponse = async (userMessage) => {
  try {
    if (!ENV.GROQ_API_KEY || ENV.GROQ_API_KEY === "your_groq_api_key") {
      return "I'm sorry, but my AI brain is not connected yet. Please add a valid GROQ_API_KEY to the .env file!";
    }

    console.log("[AI-Groq] Generating response for:", userMessage);

    const chatCompletion = await groq.chat.completions.create({
      messages: [
        {
          role: "system",
          content: "You are a helpful and friendly AI assistant in a chat application called Chatify. Keep your responses concise and engaging, suitable for a chat interface.",
        },
        {
          role: "user",
          content: userMessage,
        },
      ],
      model: "llama-3.3-70b-versatile",
    });

    const response = chatCompletion.choices[0]?.message?.content;

    if (!response) {
      throw new Error("Empty response from Groq API");
    }

    return response;
  } catch (error) {
    console.error("Error generating AI response (Groq):", error);

    if (error.status === 429) {
      return "I'm receiving too many requests right now! Groq is fast, but I need a tiny break. Try again in a few seconds.";
    }

    return "Oops! I had a bit of a brain freeze. Can you try saying that again?";
  }
};
