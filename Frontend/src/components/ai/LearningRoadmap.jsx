
import { useState } from "react";
import { generateRoadmapAPI, saveRoadmapAPI} from "../../utils/roadmapApi";
import { Link } from "react-router-dom";

const LearningRoadmap = () => {
    const [formData, setFormData] = useState({
        skill: "",
        current_level: "beginner",
        goal: "",
        duration_weeks: 8,
        hours_per_day: 2,
    });

    const [roadmap, setRoadmap] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [saveMessage, setSaveMessage] = useState("");
    const [saveError, setSaveError] = useState("");
    const [pendingRoadmap, setPendingRoadmap] = useState(null);
    const [retrying, setRetrying] = useState(false);

    const handleChange = (e) => {
        const { name, value } = e.target;

        setFormData((prev) => ({
            ...prev,
            [name]: name === "duration_weeks" || name === "hours_per_day"
                ? Number(value)
                : value,
        }));
    };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setLoading(true);
    setError("");
    setSaveMessage("");
    setSaveError("");
    setRoadmap(null);

    try {
        // Step 1: Generate roadmap using FastAPI
        const response = await generateRoadmapAPI(formData);

        if (!response.success) {
            throw new Error("Roadmap generation failed.");
        }

        // Display generated roadmap
        setRoadmap(response.roadmap);

        // Step 2: Save roadmap in MongoDB
       // Step 2: Prepare roadmap for saving
const roadmapData = {
    ...response.roadmap,
    hours_per_day: Number(formData.hours_per_day)
};

setPendingRoadmap(roadmapData);

try {
    await saveRoadmapAPI(roadmapData);

    setSaveMessage("Roadmap generated and saved successfully!");
    setPendingRoadmap(null);

} catch (saveErr) {
    setSaveError(
        saveErr.response?.data?.message ||
        "Roadmap generated, but saving failed. Please retry."
    );
}

  } catch (err) {
    if (err.response) {
        setError(
            err.response.data?.detail ||
            err.response.data?.message ||
            `Request failed with status ${err.response.status}.`
        );
    } else if (err.request) {
        setError(
            "Server is not responding. Please check your internet connection or try again."
        );
    } else {
        setError(
            err.message || "Something went wrong. Please try again."
        );
    }
}
     finally {
        setLoading(false);
    }
};

const handleRetrySave = async () => {
    if (!pendingRoadmap) return;

    setRetrying(true);
    setSaveError("");
    setSaveMessage("");

    try {
        await saveRoadmapAPI(pendingRoadmap);

        setSaveMessage("Roadmap saved successfully!");
        setPendingRoadmap(null);

    } catch (error) {
        setSaveError(
            error.response?.data?.message ||
            "Unable to save roadmap. Please try again."
        );
    } finally {
        setRetrying(false);
    }
};

    return (
        <div className="min-h-screen bg-gray-50 px-4 py-10">
            <div className="max-w-4xl mx-auto">

               <div className="mb-8">

    <div className="flex flex-wrap justify-end gap-3 mb-6">

        <Link
            to="/my-roadmaps"
            className="bg-green-600 hover:bg-green-700 text-white px-5 py-2 rounded-lg font-medium"
        >
            My Learning Roadmaps
        </Link>

    </div>

    <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900">
            AI Personalized Learning Roadmap
        </h1>

        <p className="text-gray-600 mt-2">
            Build your personalized learning journey with AI.
        </p>
    </div>

</div>

                <form
                    onSubmit={handleSubmit}
                    className="bg-white p-6 rounded-xl shadow-sm border space-y-5"
                >
                    <div>
                        <label className="block font-medium mb-2">
                            Skill You Want to Learn
                        </label>
                        <input
                            type="text"
                            name="skill"
                            value={formData.skill}
                            onChange={handleChange}
                            placeholder="e.g. Machine Learning, Python, RAG"
                            minLength={2}
                            maxLength={100}
                            required
                            className="w-full border rounded-lg p-3"
                        />
                    </div>

                    <div>
                        <label className="block font-medium mb-2">
                            Current Knowledge Level
                        </label>
                        <select
                            name="current_level"
                            value={formData.current_level}
                            onChange={handleChange}
                            className="w-full border rounded-lg p-3"
                        >
                            <option value="beginner">Beginner</option>
                            <option value="intermediate">Intermediate</option>
                            <option value="advanced">Advanced</option>
                        </select>
                    </div>

                    <div>
                        <label className="block font-medium mb-2">
                            What is Your Learning Goal?
                        </label>
                        <textarea
                            name="goal"
                            value={formData.goal}
                            onChange={handleChange}
                            placeholder="e.g. Learn ML and build real-world projects"
                            minLength={10}
                            maxLength={1000}
                            required
                            rows={4}
                            className="w-full border rounded-lg p-3"
                        />
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                        <div>
                            <label className="block font-medium mb-2">
                                Duration (Weeks)
                            </label>
                            <input
                                type="number"
                                name="duration_weeks"
                                value={formData.duration_weeks}
                                onChange={handleChange}
                                min="1"
                                max="52"
                                required
                                className="w-full border rounded-lg p-3"
                            />
                        </div>

                        <div>
                            <label className="block font-medium mb-2">
                                Study Hours Per Day
                            </label>
                            <input
                                type="number"
                                name="hours_per_day"
                                value={formData.hours_per_day}
                                onChange={handleChange}
                                min="0.5"
                                max="12"
                                step="0.5"
                                required
                                className="w-full border rounded-lg p-3"
                            />
                        </div>
                    </div>

                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg disabled:opacity-60"
                    >
                        {loading ? "Generating Roadmap..." : "Generate My Roadmap"}
                    </button>
                </form>

                {error && (
                    <div className="mt-5 p-4 bg-red-100 text-red-700 rounded-lg">
                        {error}
                    </div>
                )}

{saveMessage && (
    <div className="mt-5 p-4 bg-green-50 border border-green-200 rounded-lg">

        <p className="text-green-700 font-medium">
            {saveMessage}
        </p>

        <Link
            to="/my-roadmaps"
            className="inline-block mt-3 bg-green-600 hover:bg-green-700 text-white px-5 py-2 rounded-lg"
        >
            View My Roadmaps
        </Link>

    </div>
)}

{saveError && (
    <p className="text-red-600 mt-3">
        {saveError}
    </p>
)}

{pendingRoadmap && (
    <button
        type="button"
        onClick={handleRetrySave}
        disabled={retrying}
        className="mt-3 bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-lg disabled:opacity-60"
    >
        {retrying ? "Retrying..." : "Retry Save"}
    </button>
)}

                {roadmap && (
                    <div className="mt-10 space-y-6">
                        <div className="bg-white p-6 rounded-xl shadow-sm border">
                            <h2 className="text-2xl font-bold">
                                {roadmap.skill} Learning Roadmap
                            </h2>
                            <p className="text-gray-600 mt-2">
                                Level: {roadmap.current_level} |
                                Duration: {roadmap.total_weeks} Weeks
                            </p>
                            <p className="mt-3">{roadmap.goal}</p>
                        </div>

                        {roadmap.roadmap.map((week) => (
                            <div
                                key={week.week}
                                className="bg-white p-6 rounded-xl shadow-sm border"
                            >
                                <h3 className="text-xl font-bold text-blue-700">
                                    Week {week.week}: {week.title}
                                </h3>

                                <h4 className="font-semibold mt-4">Topics</h4>
                                <ul className="list-disc pl-6 mt-2 space-y-1">
                                    {week.topics.map((topic, index) => (
                                        <li key={index}>{topic}</li>
                                    ))}
                                </ul>

                                <h4 className="font-semibold mt-4">
                                    Practical Tasks
                                </h4>
                                <ul className="list-disc pl-6 mt-2 space-y-1">
                                    {week.practical_tasks.map((task, index) => (
                                        <li key={index}>{task}</li>
                                    ))}
                                </ul>

                                <h4 className="font-semibold mt-4">Project</h4>
                                <p className="mt-2">{week.project}</p>
                            </div>
                        ))}

                        <div className="bg-white p-6 rounded-xl shadow-sm border">
                            <h2 className="text-xl font-bold">
                                Final Capstone Project
                            </h2>
                            <p className="mt-3">{roadmap.final_project}</p>
                        </div>

                        <div className="bg-white p-6 rounded-xl shadow-sm border">
                            <h2 className="text-xl font-bold">
                                Recommended Learning Resources
                            </h2>

                            <div className="mt-4 space-y-4">
                                {roadmap.recommended_resources.map(
                                    (resource, index) => (
                                        <div key={index}>
                                            <a
                                                href={resource.url}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                className="text-blue-600 font-semibold hover:underline"
                                            >
                                                {resource.title}
                                            </a>
                                            <p className="text-sm text-gray-600">
                                                {resource.description}
                                            </p>
                                            <span className="text-xs text-gray-500">
                                                {resource.source}
                                            </span>
                                        </div>
                                    )
                                )}
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default LearningRoadmap;
