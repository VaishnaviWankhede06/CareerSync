
import { Request, Response } from "express";
import mongoose from "mongoose";
import { Roadmap } from "../models/roadmap.model";

export const saveRoadmap = async (
  req: Request,
  res: Response
): Promise<void> => {
  try {
    const userId = req.headers["userId"] as string;

    if (!userId || !mongoose.Types.ObjectId.isValid(userId)) {
      res.status(401).json({
        success: false,
        message: "Invalid or missing user authentication.",
      });
      return;
    }

    const {
      skill,
      current_level,
      goal,
      total_weeks,
      hours_per_day,
      roadmap,
      final_project,
      recommended_resources,
    } = req.body;

    if (
      !skill ||
      !current_level ||
      !goal ||
      !total_weeks ||
      !hours_per_day ||
      !Array.isArray(roadmap) ||
      !final_project
    ) {
      res.status(400).json({
        success: false,
        message: "Required roadmap details are missing.",
      });
      return;
    }


// Check whether the same roadmap already exists
const existingRoadmap = await Roadmap.findOne({
  userId,
  skill: skill.trim(),
  current_level,
  goal: goal.trim(),
  total_weeks,
  hours_per_day,
});

if (existingRoadmap) {
  res.status(409).json({
    success: false,
    message: "This roadmap already exists in your account.",
  });
  return;
}
    const savedRoadmap = await Roadmap.create({
      userId,
      skill,
      current_level,
      goal,
      total_weeks,
      hours_per_day,
      roadmap,
      final_project,
      recommended_resources: recommended_resources || [],
    });

    res.status(201).json({
      success: true,
      message: "Roadmap saved successfully.",
      roadmap: savedRoadmap,
    });
  } catch (error) {
    console.error("Save Roadmap Error:", error);

    res.status(500).json({
      success: false,
      message: "Failed to save roadmap.",
    });
  }
};




export const getMyRoadmaps = async (
  req: Request,
  res: Response
): Promise<void> => {
  try {
    const userId = req.headers["userId"] as string;

    if (!userId || !mongoose.Types.ObjectId.isValid(userId)) {
      res.status(401).json({
        success: false,
        message: "Invalid or missing user authentication.",
      });
      return;
    }

    const roadmaps = await Roadmap.find({ userId })
      .sort({ createdAt: -1 })
      .select("-__v");

    const roadmapsWithProgress = roadmaps.map((item) => {
      const completedWeeks = item.roadmap.filter(
        (week) => week.completed
      ).length;

      const progressPercentage =
        item.total_weeks > 0
          ? Math.round(
              (completedWeeks / item.total_weeks) * 100
            )
          : 0;

      return {
        ...item.toObject(),
        completed_weeks: completedWeeks,
        progress_percentage: progressPercentage,
      };
    });

    res.status(200).json({
      success: true,
      count: roadmapsWithProgress.length,
      roadmaps: roadmapsWithProgress,
    });
  } catch (error) {
    console.error("Get Roadmaps Error:", error);

    res.status(500).json({
      success: false,
      message: "Failed to fetch roadmap history.",
    });
  }
};





export const updateRoadmapProgress = async (
  req: Request,
  res: Response
): Promise<void> => {
  try {
    const userId = req.headers["userId"] as string;
    const { roadmapId, week, completed } = req.body;

    if (!mongoose.Types.ObjectId.isValid(userId)) {
      res.status(401).json({
        success: false,
        message: "Invalid user authentication.",
      });
      return;
    }

    if (
      !mongoose.Types.ObjectId.isValid(roadmapId) ||
      !Number.isInteger(week) ||
      typeof completed !== "boolean"
    ) {
      res.status(400).json({
        success: false,
        message: "Invalid roadmap progress details.",
      });
      return;
    }

    const roadmap = await Roadmap.findOneAndUpdate(
      {
        _id: roadmapId,
        userId: userId,
        "roadmap.week": week,
      },
      {
        $set: {
          "roadmap.$.completed": completed,
        },
      },
      { new: true, runValidators: true }
    );

    if (!roadmap) {
      res.status(404).json({
        success: false,
        message: "Roadmap or week not found.",
      });
      return;
    }

    res.status(200).json({
      success: true,
      message: "Roadmap progress updated successfully.",
      roadmap,
    });
  } catch (error) {
    console.error("Update Roadmap Progress Error:", error);

    res.status(500).json({
      success: false,
      message: "Failed to update roadmap progress.",
    });
  }
};
