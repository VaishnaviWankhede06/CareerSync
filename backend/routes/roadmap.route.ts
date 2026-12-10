
import express from "express";
import { saveRoadmap, getMyRoadmaps,updateRoadmapProgress, } from "../controllers/roadmap.controller";
import isAuthenticated from "../middlewares/isAuthenticated";

const router = express.Router();

router.post("/save", isAuthenticated, saveRoadmap);
router.post("/save", isAuthenticated, saveRoadmap);
router.get("/my", isAuthenticated, getMyRoadmaps);
router.patch("/progress", isAuthenticated, updateRoadmapProgress);
export default router;
