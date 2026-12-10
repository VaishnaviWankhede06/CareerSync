
import React, { useEffect, useState } from "react";
import Navbar from "../shared/Navbar";
import Footer from "../shared/Footer";
import {
    getMyRoadmapsAPI,
    updateRoadmapProgressAPI
} from "@/utils/roadmapApi";
import { toast } from "sonner";

const MyRoadmaps = () => {
    const [roadmaps, setRoadmaps] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [updating, setUpdating] = useState("");

    const fetchRoadmaps = async () => {
        try {
            setLoading(true);
            setError("");

            const response = await getMyRoadmapsAPI();
            setRoadmaps(response.roadmaps || []);

        } catch (err) {
            setError(
                err.response?.data?.message ||
                "Unable to load your roadmaps. Please login again."
            );
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchRoadmaps();
    }, []);

    const handleProgress = async (roadmapId, week, completed) => {
        const updateKey = `${roadmapId}-${week}`;
        setUpdating(updateKey);

        try {
            await updateRoadmapProgressAPI({
                roadmapId,
                week,
                completed: !completed
            });

            toast.success("Learning progress updated!");
            await fetchRoadmaps();

        } catch (err) {
            toast.error(
                err.response?.data?.message ||
                "Unable to update progress."
            );
        } finally {
            setUpdating("");
        }
    };

    return (
        <div className="min-h-screen flex flex-col">
            <Navbar />

            <main className="flex-1 max-w-6xl mx-auto w-full px-4 py-10">
                <h1 className="text-3xl font-bold mb-2">
                    My Learning Roadmaps
                </h1>

                <p className="text-gray-500 mb-8">
                    Track your learning journey and complete your weekly goals.
                </p>

                {loading && (
                    <p className="text-center py-10">
                        Loading your roadmaps...
                    </p>
                )}

                {!loading && error && (
                    <div className="text-red-600 text-center py-10">
                        {error}
                        <button
                            onClick={fetchRoadmaps}
                            className="block mx-auto mt-3 underline"
                        >
                            Try Again
                        </button>
                    </div>
                )}

                {!loading && !error && roadmaps.length === 0 && (
                    <div className="text-center border rounded-lg p-10">
                        <h2 className="text-xl font-semibold mb-2">
                            No Roadmaps Yet
                        </h2>
                        <p className="text-gray-500 mb-4">
                            Generate your first personalized learning roadmap.
                        </p>
                        <a
                            href="/learning-roadmap"
                            className="text-blue-600 underline"
                        >
                            Generate Roadmap
                        </a>
                    </div>
                )}

                {!loading && !error && roadmaps.map((item) => (
                    <section
                        key={item._id}
                        className="border rounded-xl p-6 mb-6 shadow-sm"
                    >
                        <div className="flex flex-wrap justify-between gap-4 mb-4">
                            <div>
                                <h2 className="text-2xl font-bold">
                                    {item.skill}
                                </h2>
                                <p className="text-gray-500 mt-1">
                                    Level: {item.current_level}
                                </p>
                                <p className="mt-2">
                                    Goal: {item.goal}
                                </p>
                            </div>

                            <div className="text-sm text-gray-600">
                                {item.total_weeks} Weeks
                                <p>{item.hours_per_day} Hours / Day</p>
                            </div>
                        </div>

                        <div className="mb-6">
                            <div className="flex justify-between mb-2">
                                <span className="font-medium">
                                    Learning Progress
                                </span>
                                <span className="font-semibold">
                                    {item.progress_percentage ?? 0}%
                                </span>
                            </div>

                            <div className="w-full bg-gray-200 rounded-full h-3">
                                <div
                                    className="bg-blue-600 h-3 rounded-full"
                                    style={{
                                        width: `${item.progress_percentage ?? 0}%`
                                    }}
                                />
                            </div>

                            <p className="text-sm text-gray-500 mt-2">
                                {item.completed_weeks ?? 0} of {item.total_weeks} weeks completed
                            </p>
                        </div>

                        <h3 className="text-lg font-semibold mb-4">
                            Weekly Learning Plan
                        </h3>

                        {item.roadmap?.map((week) => {
                            const updateKey = `${item._id}-${week.week}`;

                            return (
                                <div
                                    key={week.week}
                                    className="border rounded-lg p-4 mb-4"
                                >
                                    <div className="flex flex-wrap justify-between gap-3">
                                        <h4 className="font-semibold">
                                            Week {week.week}: {week.title}
                                        </h4>

                                        <button
                                            disabled={updating === updateKey}
                                            onClick={() =>
                                                handleProgress(
                                                    item._id,
                                                    week.week,
                                                    week.completed
                                                )
                                            }
                                            className={`px-4 py-2 rounded-md text-sm ${
                                                week.completed
                                                    ? "bg-green-100 text-green-700"
                                                    : "bg-blue-600 text-white"
                                            }`}
                                        >
                                            {updating === updateKey
                                                ? "Updating..."
                                                : week.completed
                                                ? "Mark Incomplete"
                                                : "Mark Complete"}
                                        </button>
                                    </div>

                                    <div className="mt-3">
                                        <p className="font-medium">Topics</p>
                                        <ul className="list-disc ml-6 text-gray-600">
                                            {week.topics?.map((topic, index) => (
                                                <li key={index}>{topic}</li>
                                            ))}
                                        </ul>
                                    </div>

                                    <div className="mt-3">
                                        <p className="font-medium">
                                            Practical Tasks
                                        </p>
                                        <ul className="list-disc ml-6 text-gray-600">
                                            {week.practical_tasks?.map((task, index) => (
                                                <li key={index}>{task}</li>
                                            ))}
                                        </ul>
                                    </div>

                                    <p className="mt-3">
                                        <strong>Project:</strong> {week.project}
                                    </p>
                                </div>
                            );
                        })}

                        <div className="mt-5 bg-gray-50 p-4 rounded-lg">
                            <h3 className="font-semibold">
                                Final Project
                            </h3>
                            <p className="text-gray-600 mt-1">
                                {item.final_project}
                            </p>
                        </div>
                    </section>
                ))}
            </main>

            <Footer />
        </div>
    );
};

export default MyRoadmaps;
