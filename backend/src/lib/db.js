import mongoose from "mongoose";
import { ENV } from "./env.js";
import User from "../models/User.js";
import bcrypt from "bcryptjs";

export const connectDB = async () => {
  try {
    const { MONGO_URI } = ENV;
    if (!MONGO_URI) throw new Error("MONGO_URI is not set");

    const conn = await mongoose.connect(ENV.MONGO_URI);
    console.log("MONGODB CONNECTED:", conn.connection.host);

    // Ensure AI Bot user exists
    await seedAIBot();
  } catch (error) {
    console.error("Error connection to MONGODB:", error);
    process.exit(1); // 1 status code means fail, 0 means success
  }
};

const seedAIBot = async () => {
  try {
    const aiBotEmail = "ai.bot@chatify.com";
    const existingBot = await User.findOne({ email: aiBotEmail });

    if (!existingBot) {
      const hashedPassword = await bcrypt.hash("chatify_ai_bot_secure_pass_2026", 10);
      const aiBot = new User({
        email: aiBotEmail,
        fullName: "Chatify AI Assistant",
        password: hashedPassword,
        profilePic: "https://cdn-icons-png.flaticon.com/512/4712/4712035.png", // Friendly robot icon
      });
      await aiBot.save();
      console.log("AI Bot user seeded successfully");
    }
  } catch (error) {
    console.error("Error seeding AI Bot:", error);
  }
};
