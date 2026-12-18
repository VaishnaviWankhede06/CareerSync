
import { Request, Response } from "express";
import { askRAGQuestion, uploadRAGDocument,getRAGDocuments, } from "../services/ai.service";


export const askAIQuestion = async (
  req: Request,
  res: Response
): Promise<void> => {
  try {
    const { question, top_k, source, history } = req.body;

    if (
      typeof question !== "string" ||
      question.trim().length < 3
    ) {
      res.status(400).json({
        success: false,
        message: "Please provide a valid question.",
      });
      return;
    }

    const userId = req.headers["userId"];

    if (typeof userId !== "string" || !userId) {
      res.status(401).json({
        success: false,
        message: "User authentication required.",
      });
      return;
    }

    // Validate conversation history
    if (
      history !== undefined &&
      (
        !Array.isArray(history) ||
        history.length > 20 ||
        !history.every(
          (message: any) =>
            message &&
            ["user", "assistant"].includes(message.role) &&
            typeof message.content === "string" &&
            message.content.trim().length > 0 &&
            message.content.length <= 4000
        )
      )
    ) {
      res.status(400).json({
        success: false,
        message: "Invalid conversation history.",
      });
      return;
    }

    const result = await askRAGQuestion(
      question.trim(),
      top_k || 5,
      source,
      userId,
      history || []
    );

    res.status(200).json({
      success: true,
      ...result,
    });
  } catch (error) {
    console.error("AI Question Error:", error);

    res.status(502).json({
      success: false,
      message: "AI service is currently unavailable.",
    });
  }
};


export const uploadDocument = async (
  req: Request,
  res: Response
): Promise<void> => {
  try {
    const file = req.file;
    const userId = req.headers["userId"];

if (typeof userId !== "string" || !userId) {
  res.status(401).json({
    success: false,
    message: "User authentication required.",
  });
  return;
}

    if (!file) {
      res.status(400).json({
        success: false,
        message: "Please upload a PDF or TXT file.",
      });
      return;
    }

    const allowedTypes = [
      "application/pdf",
      "text/plain",
    ];

    if (!allowedTypes.includes(file.mimetype)) {
      res.status(400).json({
        success: false,
        message: "Only PDF and TXT files are allowed.",
      });
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      res.status(400).json({
        success: false,
        message: "File size must not exceed 5 MB.",
      });
      return;
    }

    const result = await uploadRAGDocument(file, userId);

    res.status(200).json({
      success: true,
      ...result,
    });
  } catch (error: any) {
    console.error("Document Upload Error:", error);

    res.status(error.response?.status || 502).json({
      success: false,
      message:
        error.response?.data?.detail ||
        "Document upload or indexing failed.",
    });
  }
};


export const getUserRAGDocuments = async (
  req: any,
  res: any
) => {
  try {
    const userId = req.headers["userId"];

    if (typeof userId !== "string" || !userId) {
      return res.status(401).json({
        success: false,
        message: "User authentication required.",
      });
    }

    const result = await getRAGDocuments(userId);

    return res.status(200).json({
      success: true,
      ...result,
    });
  } catch (error: any) {
    console.error("Get RAG Documents Error:", error.message);

    return res.status(500).json({
      success: false,
      message: "Failed to fetch documents.",
    });
  }
};