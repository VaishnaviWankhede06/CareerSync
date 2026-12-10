
import mongoose from "mongoose";

const roadmapWeekSchema = new mongoose.Schema(
  {
    week: {
      type: Number,
      required: true,
    },
    title: {
      type: String,
      required: true,
    },
    topics: [{
      type: String,
    }],
    practical_tasks: [{
      type: String,
    }],
    project: {
      type: String,
      required: true,
    },
    completed: {
      type: Boolean,
      default: false,
    },
  },
  { _id: false }
);

const recommendedResourceSchema = new mongoose.Schema(
  {
    title: String,
    skill: String,
    level: String,
    description: String,
    url: String,
    source: String,
  },
  { _id: false }
);

const roadmapSchema = new mongoose.Schema(
  {
    userId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: "User",
      required: true,
      index: true,
    },
    skill: {
      type: String,
      required: true,
    },
    current_level: {
      type: String,
      enum: ["beginner", "intermediate", "advanced"],
      required: true,
    },
    goal: {
      type: String,
      required: true,
    },
    total_weeks: {
      type: Number,
      required: true,
    },
    hours_per_day: {
      type: Number,
      required: true,
    },
    roadmap: [roadmapWeekSchema],
    final_project: {
      type: String,
      required: true,
    },
    recommended_resources: [recommendedResourceSchema],
  },
  { timestamps: true }
);

export const Roadmap = mongoose.model("Roadmap", roadmapSchema);
