
import express from "express";
import {
  askAIQuestion,
  uploadDocument,
  getUserRAGDocuments,
} from "../controllers/ai.controller";
import isAuthenticated from "../middlewares/isAuthenticated";
import { singleUpload } from "../middlewares/mutler";

const router = express.Router();

// Ask questions using indexed documents
router.post("/ask", isAuthenticated, askAIQuestion);
router.get("/documents", isAuthenticated, getUserRAGDocuments);
// Upload and index PDF/TXT documents
router.post(
  "/upload",
  isAuthenticated,
  singleUpload,
  uploadDocument
  
);


export default router;
