
import { useState } from "react";
import {
    analyzeResumeAPI,
    matchResumeWithJobAPI,
} from "../../utils/aiApi";

const ResumeAnalyzer = () => {
    const [mode, setMode] = useState("resume");
    const [file, setFile] = useState(null);
    const [jobDescription, setJobDescription] = useState("");
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const handleFileChange = (event) => {
        const selectedFile = event.target.files?.[0];

        setError("");
        setResult(null);

        if (!selectedFile) {
            setFile(null);
            return;
        }

        if (
            selectedFile.type !== "application/pdf" ||
            !selectedFile.name.toLowerCase().endsWith(".pdf")
        ) {
            setFile(null);
            setError("Please upload a valid PDF file.");
            event.target.value = "";
            return;
        }

        if (selectedFile.size > 5 * 1024 * 1024) {
            setFile(null);
            setError("File size must be less than 5 MB.");
            event.target.value = "";
            return;
        }

        setFile(selectedFile);
    };

    const handleAnalyze = async () => {
        if (!file) {
            setError("Please upload your resume first.");
            return;
        }

        if (mode === "job" && jobDescription.trim().length < 30) {
            setError("Please enter a Job Description with at least 30 characters.");
            return;
        }

        try {
            setLoading(true);
            setError("");
            setResult(null);

            const response =
                mode === "resume"
                    ? await analyzeResumeAPI(file)
                    : await matchResumeWithJobAPI(file, jobDescription);

            setResult(response);
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                err.message ||
                "Something went wrong. Please try again."
            );
        } finally {
            setLoading(false);
        }
    };

    const analysis = result?.analysis;

    return (
        <div className="min-h-screen bg-gray-50 p-4 md:p-8">
            <div className="mx-auto max-w-5xl">

                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-800">
                        AI Resume Analyzer
                    </h1>
                    <p className="mt-2 text-gray-600">
                        Analyze your resume and discover how well it matches
                        your target job.
                    </p>
                </div>

                {/* Feature Selection */}
                <div className="mb-6 flex flex-wrap gap-3">
                    <button
                        onClick={() => {
                            setMode("resume");
                            setResult(null);
                            setError("");
                        }}
                        className={`rounded-lg px-5 py-3 font-medium ${
                            mode === "resume"
                                ? "bg-blue-600 text-white"
                                : "bg-white text-gray-700 border"
                        }`}
                    >
                        Resume Analysis
                    </button>

                    <button
                        onClick={() => {
                            setMode("job");
                            setResult(null);
                            setError("");
                        }}
                        className={`rounded-lg px-5 py-3 font-medium ${
                            mode === "job"
                                ? "bg-blue-600 text-white"
                                : "bg-white text-gray-700 border"
                        }`}
                    >
                        Job Match Analysis
                    </button>
                </div>

                {/* Upload Section */}
                <div className="rounded-xl border bg-white p-6 shadow-sm">
                    <h2 className="mb-4 text-xl font-semibold text-gray-800">
                        Upload Your Resume
                    </h2>

                    <input
                        type="file"
                        accept=".pdf,application/pdf"
                        onChange={handleFileChange}
                        className="block w-full rounded-lg border p-3 text-sm"
                    />

                    {file && (
                        <p className="mt-3 text-sm text-green-700">
                            Selected: {file.name}
                        </p>
                    )}

                    {mode === "job" && (
                        <div className="mt-6">
                            <label className="mb-2 block font-medium text-gray-700">
                                Job Description
                            </label>

                            <textarea
                                value={jobDescription}
                                onChange={(event) =>
                                    setJobDescription(event.target.value)
                                }
                                rows={7}
                                maxLength={20000}
                                placeholder="Paste the complete job description here..."
                                className="w-full rounded-lg border p-3 outline-none focus:border-blue-500"
                            />

                            <p className="mt-1 text-right text-xs text-gray-500">
                                {jobDescription.length}/20000 characters
                            </p>
                        </div>
                    )}

                    {error && (
                        <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
                            {error}
                        </p>
                    )}

                    <button
                        onClick={handleAnalyze}
                        disabled={loading}
                        className="mt-6 w-full rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                    >
                        {loading
                            ? "Analyzing... Please wait"
                            : mode === "resume"
                                ? "Analyze Resume"
                                : "Analyze Job Match"}
                    </button>
                </div>

                {/* Results */}
                {result && analysis && (
                    <div className="mt-8 space-y-6">

                        {/* Score */}
                        <div className="rounded-xl border bg-white p-6 shadow-sm">
                            <h2 className="text-xl font-bold text-gray-800">
                                Analysis Results
                            </h2>

                            <div className="mt-5 flex flex-wrap items-center gap-6">
                                <div>
                                    <p className="text-sm text-gray-500">
                                        {mode === "resume"
                                            ? "Resume Score"
                                            : "Job Match Score"}
                                    </p>

                                    <p className="text-5xl font-bold text-blue-600">
                                        {mode === "resume"
                                            ? analysis.resume_score
                                            : result.job_match_score}
                                        <span className="text-2xl">/100</span>
                                    </p>
                                </div>
 
                                {mode === "job" && (
    <div>
        <p className="text-sm text-gray-500">
            Required Skills Score
        </p>

        <p className="text-3xl font-bold text-green-600">
            {result.required_skills_score ?? 0}
            <span className="text-lg">/100</span>
        </p>
    </div>
)}
                                
                                {mode === "resume" && (
                                    <div className="flex-1">
                                        {Object.entries(
                                            analysis.score_breakdown || {}
                                        ).map(([key, value]) => (
                                            <div key={key} className="mb-3">
                                                <div className="mb-1 flex justify-between text-sm">
                                                    <span className="capitalize text-gray-600">
                                                        {key.replaceAll("_", " ")}
                                                    </span>
                                                    <span className="font-medium">
                                                        {value}/25
                                                    </span>
                                                </div>

                                                <div className="h-2 rounded-full bg-gray-200">
                                                    <div
                                                        className="h-2 rounded-full bg-blue-600"
                                                        style={{
                                                            width: `${(value / 25) * 100}%`,
                                                        }}
                                                    />
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </div>

                        {mode === "resume" ? (
                            <>
                                <ResultList
                                    title="Skills"
                                    items={analysis.skills}
                                />
                                <ResultList
                                    title="Education"
                                    items={analysis.education}
                                />
                                <ResultList
                                    title="Projects"
                                    items={analysis.projects}
                                />
                                <ResultList
                                    title="Strengths"
                                    items={analysis.strengths}
                                />
                                <ResultList
                                    title="Weaknesses"
                                    items={analysis.weaknesses}
                                />
                                <ResultList
                                    title="Suggested Improvements"
                                    items={analysis.improvements}
                                />
                            </>
                        ) : (
                            <>
                                <div className="rounded-xl border bg-white p-6 shadow-sm">
                                    <h3 className="mb-3 text-lg font-semibold">
                                        Overall Job Fit
                                    </h3>
                                    <p className="text-gray-600">
                                        {analysis.overall_fit_summary}
                                    </p>
                                </div>

                                <div className="rounded-xl border bg-white p-6 shadow-sm">
                                    <h3 className="mb-4 text-lg font-semibold">
                                        Skill Assessment
                                    </h3>

                                    <div className="space-y-4">
                                        {analysis.skill_assessments?.map(
                                            (item, index) => (
                                                <div
                                                    key={`${item.skill}-${index}`}
                                                    className="rounded-lg border p-4"
                                                >
                                                    <div className="flex flex-wrap items-center justify-between gap-2">
                                                        <span className="font-semibold text-gray-800">
                                                            {item.skill}
                                                        </span>

                                                        <span className={`rounded-full px-3 py-1 text-xs font-medium ${
                                                            item.status === "matched"
                                                                ? "bg-green-100 text-green-700"
                                                                : item.status === "partially_matched"
                                                                    ? "bg-yellow-100 text-yellow-700"
                                                                    : "bg-red-100 text-red-700"
                                                        }`}>
                                                            {item.status.replaceAll("_", " ")}
                                                        </span>
                                                    </div>

                                                    <p className="mt-2 text-xs text-gray-500">
                                                        Importance: {item.importance}
                                                    </p>

                                                    {item.resume_evidence && (
                                                        <p className="mt-2 text-sm text-gray-600">
                                                            Evidence: {item.resume_evidence}
                                                        </p>
                                                    )}
                                                </div>
                                            )
                                        )}
                                    </div>
                                </div>

                                <ResultList
                                    title="Strengths"
                                    items={analysis.strengths}
                                />
                                <ResultList
                                    title="Skill Gaps"
                                    items={analysis.skill_gaps}
                                />
                                <ResultList
                                    title="Recommendations"
                                    items={analysis.recommendations}
                                />
                            </>
                        )}

                        <p className="text-xs text-gray-500">
                            AI-generated scores and suggestions are estimates
                            based on the uploaded resume and provided job
                            description. They are not a guarantee of selection.
                        </p>
                    </div>
                )}
            </div>
        </div>
    );
};

const ResultList = ({ title, items = [] }) => {
    return (
        <div className="rounded-xl border bg-white p-6 shadow-sm">
            <h3 className="mb-3 text-lg font-semibold text-gray-800">
                {title}
            </h3>

            {items.length > 0 ? (
                <ul className="list-inside list-disc space-y-2 text-gray-600">
                    {items.map((item, index) => (
                        <li key={`${title}-${index}`}>{item}</li>
                    ))}
                </ul>
            ) : (
                <p className="text-sm text-gray-500">
                    No information available.
                </p>
            )}
        </div>
    );
};

export default ResumeAnalyzer;
