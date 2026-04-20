'use client';

import { useState, useCallback } from 'react';
import Header from './components/Header';
import UploadZone from './components/UploadZone';
import ResultsDashboard from './components/ResultsDashboard';
import { ImagePrediction, BiomassTarget, PredictionResponse, ApiError } from './types';
import { TARGET_METADATA } from './constants';

const API_BASE_URL = 'http://localhost:8000';

export default function Home() {
    const [images, setImages] = useState<ImagePrediction[]>([]);

    const handleFilesSelected = useCallback((files: File[]) => {
        const newImages: ImagePrediction[] = files.map(file => ({
            file,
            previewUrl: URL.createObjectURL(file),
            predictions: null,
            isLoading: false,
            error: null,
        }));

        setImages(prev => [...prev, ...newImages]);
    }, []);

    const handleRemoveImage = (index: number) => {
        setImages(prev => {
            const imgToRemove = prev[index];
            URL.revokeObjectURL(imgToRemove.previewUrl);
            return prev.filter((_, i) => i !== index);
        });
    };

    const handleReset = () => {
        images.forEach(img => URL.revokeObjectURL(img.previewUrl));
        setImages([]);
    };

    // ============================================================================
    // API Logic
    // ============================================================================

    const predictSingleImage = async (index: number) => {
        const image = images[index];
        if (!image || image.isLoading) return;

        setImages(prev => prev.map((img, i) => i === index ? { ...img, isLoading: true, error: null } : img));

        try {
            const formData = new FormData();
            formData.append('file', image.file);

            const response = await fetch(`${API_BASE_URL}/predict`, {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const errorData: ApiError = await response.json();
                throw new Error(errorData.detail || 'Prediction failed');
            }

            const data: PredictionResponse = await response.json();

            const predictionArray: BiomassTarget[] = Object.entries(data.predictions).map(([name, value]) => ({
                name,
                value,
                weight: TARGET_METADATA[name]?.weight || 0,
                description: TARGET_METADATA[name]?.description || name,
                info: TARGET_METADATA[name]?.info,
            }));

            predictionArray.sort((a, b) => b.weight - a.weight);

            setImages(prev => prev.map((img, i) =>
                i === index ? { ...img, predictions: predictionArray, isLoading: false } : img
            ));

        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to connect';
            setImages(prev => prev.map((img, i) =>
                i === index ? { ...img, error: errorMessage, isLoading: false } : img
            ));
        }
    };

    const handlePredictAll = async () => {
        const promises = images.map((img, i) => {
            if (!img.predictions && !img.isLoading) {
                return predictSingleImage(i);
            }
            return Promise.resolve();
        });
        await Promise.all(promises);
    };

    const handleDownloadCSV = () => {
        if (images.length === 0) return;
        let csvContent = 'Filename,Dry_Green_g,Dry_Dead_g,Dry_Clover_g,GDM_g,Dry_Total_g\n';

        images.forEach((image) => {
            if (image.predictions) {
                const row = [
                    image.file.name,
                    ...image.predictions.map((p) => p.value.toFixed(2)),
                ].join(',');
                csvContent += row + '\n';
            }
        });

        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `biomass_predictions_${new Date().toISOString().split('T')[0]}.csv`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
    };

    // ============================================================================
    // Render
    // ============================================================================

    return (
        <div className="min-h-screen flex flex-col font-sans">
            <Header />

            <main className="flex-grow flex flex-col pt-6 pb-12">
                {images.length === 0 ? (
                    <div className="flex-grow flex items-center justify-center p-6 animate-fade-in-up">
                        <div className="w-full max-w-2xl h-[400px]">
                            <UploadZone onFilesSelected={handleFilesSelected} />
                        </div>
                    </div>
                ) : (
                    <div className="container mx-auto px-4 md:px-6 space-y-8 animate-fade-in">
                        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                            <div>
                                <h2 className="text-2xl font-bold text-gray-800">Pasture Analysis Workspace</h2>
                                <p className="text-gray-500 text-sm">Review predictions, compare targets, and export data.</p>
                            </div>

                            <div className="flex items-center gap-3">
                                <div className="h-10 w-[200px]">
                                    <UploadZone onFilesSelected={handleFilesSelected} isCompact={true} />
                                </div>
                                <button
                                    onClick={handleReset}
                                    className="h-10 px-4 rounded-xl border border-red-100 text-red-600 bg-red-50 hover:bg-red-100 font-medium text-sm transition-colors"
                                >
                                    Clear All
                                </button>
                            </div>
                        </div>

                        <ResultsDashboard
                            images={images}
                            onRemove={handleRemoveImage}
                            onPredictAll={handlePredictAll}
                            onDownloadCSV={handleDownloadCSV}
                        />
                    </div>
                )}
            </main>
        </div>
    );
}
