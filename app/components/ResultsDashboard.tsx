'use client';

import { useState, useEffect } from 'react';
import { ImagePrediction } from '../types';
import { TARGET_NAMES, TARGET_METADATA } from '../constants';
import StatCard from './StatCard';
import ImageComparisonSlider from './ImageComparisonSlider';
import Tooltip, { InfoIcon } from './Tooltip';
import BiomassChart from './BiomassChart';
import ZoomableImage from './ZoomableImage';

interface ResultsDashboardProps {
    images: ImagePrediction[];
    onRemove: (index: number) => void;
    onPredictAll: () => Promise<void>;
    onDownloadCSV: () => void;
}

export default function ResultsDashboard({
    images,
    onRemove,
    onPredictAll,
    onDownloadCSV
}: ResultsDashboardProps) {
    const [viewMode, setViewMode] = useState<'single' | 'grid' | 'comparison' | 'slider'>('single');
    const [selectedIndex, setSelectedIndex] = useState(0);
    const [comparisonIndices, setComparisonIndices] = useState<[number, number]>([0, 1]);

    useEffect(() => {
        if (selectedIndex >= images.length) {
            setSelectedIndex(Math.max(0, images.length - 1));
        }
    }, [images.length, selectedIndex]);

    useEffect(() => {
        if (images.length < 2 && (viewMode === 'comparison' || viewMode === 'slider')) {
            setViewMode('single');
        }
    }, [images.length, viewMode]);

    const selectedImage = images[selectedIndex];

    return (
        <div className="space-y-6 animate-float-up">
            <div className="glass-panel rounded-2xl p-2 flex flex-col md:flex-row items-center justify-between gap-4">

                <div className="flex bg-gray-100/50 p-1 rounded-xl">
                    <button
                        onClick={() => setViewMode('single')}
                        className={`px-5 py-2.5 rounded-lg text-base font-medium transition-all ${viewMode === 'single' ? 'bg-white shadow text-emerald-600' : 'text-gray-500 hover:text-gray-800'
                            }`}
                    >
                        Dashboard
                    </button>
                    <button
                        onClick={() => setViewMode('comparison')}
                        disabled={images.length < 2}
                        className={`px-5 py-2.5 rounded-lg text-base font-medium transition-all ${viewMode === 'comparison' ? 'bg-white shadow text-emerald-600' :
                            images.length < 2 ? 'text-gray-300 cursor-not-allowed' : 'text-gray-500 hover:text-gray-800'
                            }`}
                    >
                        Table
                    </button>
                    <button
                        onClick={() => setViewMode('slider')}
                        disabled={images.length < 2}
                        className={`px-5 py-2.5 rounded-lg text-base font-medium transition-all ${viewMode === 'slider' ? 'bg-white shadow text-emerald-600' :
                            images.length < 2 ? 'text-gray-300 cursor-not-allowed' : 'text-gray-500 hover:text-gray-800'
                            }`}
                    >
                        Compare
                    </button>
                </div>

                <div className="flex items-center gap-2">
                    {images.some(img => !img.predictions && !img.isLoading) && (
                        <button
                            onClick={onPredictAll}
                            className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white text-base font-medium rounded-xl shadow-lg shadow-emerald-200 transition-all flex items-center gap-2 group"
                        >
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-5 h-5 group-hover:animate-pulse">
                                <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 00-2.456 2.456zM16.894 20.567L16.5 21.75l-.394-1.183a2.25 2.25 0 00-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 001.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 001.423 1.423l1.183.394-1.183.394a2.25 2.25 0 00-1.423 1.423z" />
                            </svg>
                            Analyze All
                        </button>
                    )}
                    {images.some(img => img.predictions) && (
                        <button
                            onClick={onDownloadCSV}
                            className="px-5 py-2.5 bg-white border border-gray-200 text-gray-700 hover:bg-gray-50 text-base font-medium rounded-xl transition-all flex items-center gap-2"
                        >
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-5 h-5">
                                <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5M16.5 12L12 16.5m0 0L7.5 12m4.5 4.5V3" />
                            </svg>
                            Export CSV
                        </button>
                    )}
                </div>
            </div>

            <div className="min-h-[500px]">
                {viewMode === 'single' && selectedImage && (
                    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">

                        <div className="lg:col-span-7 flex flex-col gap-4">
                            <div className="glass-card rounded-3xl overflow-hidden p-1 relative group">
                                <div className="absolute top-4 left-4 z-10 glass-panel px-3 py-1 rounded-full text-sm font-semibold text-gray-700 pointer-events-none">
                                    {selectedImage.file.name}
                                </div>

                                <div className="relative aspect-[4/3] bg-gray-50 rounded-2xl overflow-hidden">
                                    <ZoomableImage
                                        src={selectedImage.previewUrl}
                                        alt="Analysis Target"
                                    />

                                    {selectedImage.isLoading && (
                                        <div className="absolute inset-0 bg-white/50 backdrop-blur-sm flex items-center justify-center z-30">
                                            <div className="flex flex-col items-center gap-3">
                                                <div className="w-12 h-12 border-4 border-emerald-500 border-t-transparent rounded-full animate-spin"></div>
                                                <span className="font-semibold text-emerald-700 text-lg">Analyzing Biomass...</span>
                                            </div>
                                        </div>
                                    )}
                                    {selectedImage.error && (
                                        <div className="absolute inset-0 bg-red-50/90 backdrop-blur-sm flex items-center justify-center p-6 text-center text-red-600 text-lg z-30">
                                            {selectedImage.error}
                                        </div>
                                    )}
                                </div>

                                {images.length > 1 && (
                                    <div className="absolute bottom-4 left-0 right-0 flex justify-center gap-2 z-20">
                                        <button
                                            onClick={() => setSelectedIndex(prev => Math.max(0, prev - 1))}
                                            disabled={selectedIndex === 0}
                                            className="p-3 bg-white/90 shadow-lg rounded-full disabled:opacity-50 hover:scale-110 transition-transform text-gray-700"
                                            title="Previous Image"
                                        >
                                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2.5} stroke="currentColor" className="w-5 h-5">
                                                <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 19.5L8.25 12l7.5-7.5" />
                                            </svg>
                                        </button>
                                        <span className="px-4 py-3 bg-white/90 shadow-lg rounded-full text-sm font-semibold text-gray-700">
                                            {selectedIndex + 1} / {images.length}
                                        </span>
                                        <button
                                            onClick={() => setSelectedIndex(prev => Math.min(images.length - 1, prev + 1))}
                                            disabled={selectedIndex === images.length - 1}
                                            className="p-3 bg-white/90 shadow-lg rounded-full disabled:opacity-50 hover:scale-110 transition-transform text-gray-700"
                                            title="Next Image"
                                        >
                                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2.5} stroke="currentColor" className="w-5 h-5">
                                                <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5" />
                                            </svg>
                                        </button>
                                    </div>
                                )}
                            </div>

                            {images.length > 1 && (
                                <div className="flex gap-2 overflow-x-auto pb-2 px-1 scrollbar-hide">
                                    {images.map((img, idx) => (
                                        <button
                                            key={idx}
                                            onClick={() => setSelectedIndex(idx)}
                                            className={`
                        relative flex-shrink-0 w-20 h-20 rounded-xl overflow-hidden border-2 transition-all
                        ${selectedIndex === idx ? 'border-emerald-500 ring-2 ring-emerald-100' : 'border-transparent opacity-60 hover:opacity-100'}
                      `}
                                        >
                                            <img src={img.previewUrl} className="w-full h-full object-cover" />
                                            {img.predictions && (
                                                <div className="absolute bottom-0 right-0 w-4 h-4 bg-emerald-500 rounded-tl-lg"></div>
                                            )}
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>

                        <div className="lg:col-span-5 flex flex-col gap-4">
                            <div className="glass-panel rounded-2xl p-6 h-full">
                                <div className="flex items-center justify-between mb-6">
                                    <h2 className="text-2xl font-bold text-gray-800">Analysis Results</h2>
                                    {selectedImage.predictions && (
                                        <span className="px-3 py-1 bg-green-100 text-green-700 text-sm font-bold rounded-full uppercase">
                                            Complete
                                        </span>
                                    )}
                                </div>

                                {!selectedImage.predictions ? (
                                    <div className="h-64 flex flex-col items-center justify-center text-gray-400 border-2 border-dashed border-gray-200 rounded-xl">
                                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1} stroke="currentColor" className="w-16 h-16 mb-3 opacity-20">
                                            <path strokeLinecap="round" strokeLinejoin="round" d="M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 013 19.875v-6.75zM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 01-1.125-1.125V8.625zM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 01-1.125-1.125V4.125z" />
                                        </svg>
                                        <p className="text-lg">No data available</p>
                                        {!selectedImage.isLoading && (
                                            <p className="text-sm mt-1">Click "Analyze" to process</p>
                                        )}
                                    </div>
                                ) : (
                                    <div className="grid grid-cols-1 gap-4">
                                        <div className="bg-white/50 rounded-2xl p-2 border border-white/50 shadow-sm">
                                            <h3 className="text-sm font-bold text-gray-500 uppercase tracking-wider text-center mt-2 mb-1">Composition</h3>
                                            <BiomassChart predictions={selectedImage.predictions} />
                                        </div>

                                        {selectedImage.predictions.filter(p => p.name === 'Dry_Total_g').map(target => (
                                            <StatCard
                                                key={target.name}
                                                label="Dry Total"
                                                value={target.value}
                                                weight={target.weight}
                                                description={target.description}
                                                info={target.info}
                                                colorClass={TARGET_METADATA[target.name].color}
                                                isPrimary={true}
                                            />
                                        ))}

                                        <div className="grid grid-cols-2 gap-4">
                                            {selectedImage.predictions.filter(p => p.name !== 'Dry_Total_g').map(target => (
                                                <StatCard
                                                    key={target.name}
                                                    label={target.name.replace('_g', '').replace(/_/g, ' ')}
                                                    value={target.value}
                                                    weight={target.weight}
                                                    description={target.description}
                                                    info={target.info}
                                                    colorClass={TARGET_METADATA[target.name].color}
                                                />
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                )}

                {viewMode === 'comparison' && (
                    <div className="glass-panel rounded-3xl overflow-hidden p-6 animate-fade-in">
                        <div className="overflow-x-auto">
                            <table className="w-full text-left border-collapse">
                                <thead>
                                    <tr className="border-b border-gray-100">
                                        <th className="py-4 px-4 text-sm uppercase tracking-wider text-gray-500 font-semibold">Image</th>
                                        {TARGET_NAMES.map(name => (
                                            <th key={name} className="py-4 px-4 text-right text-sm uppercase tracking-wider text-gray-500 font-semibold">
                                                <div className="flex items-center justify-end gap-1">
                                                    {name.replace('_g', '').replace(/_/g, ' ')}
                                                    <Tooltip content={TARGET_METADATA[name]?.info || ''}>
                                                        <InfoIcon className="w-5 h-5 text-gray-400 hover:text-gray-600 cursor-help" />
                                                    </Tooltip>
                                                </div>
                                            </th>
                                        ))}
                                        <th className="py-4 px-4"></th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {images.map((img, idx) => (
                                        <tr key={idx} className="group hover:bg-gray-50 transition-colors border-b border-gray-50 last:border-0 relative">
                                            <td className="py-4 px-4">
                                                <div className="flex items-center gap-3">
                                                    <img src={img.previewUrl} className="w-14 h-14 rounded-lg object-cover shadow-sm" />
                                                    <span className="text-base font-medium text-gray-900">{img.file.name}</span>
                                                    {img.isLoading && (
                                                        <div className="w-4 h-4 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin"></div>
                                                    )}
                                                </div>
                                            </td>
                                            {img.predictions ? (
                                                img.predictions.map(p => (
                                                    <td key={p.name} className="py-4 px-4 text-right font-medium text-gray-800 text-lg">
                                                        {p.value.toFixed(1)} <span className="text-sm text-gray-400">g</span>
                                                    </td>
                                                ))
                                            ) : (
                                                <td colSpan={5} className="py-4 px-4 text-center text-sm text-gray-400 italic">
                                                    Pending Analysis
                                                </td>
                                            )}
                                            <td className="py-4 px-4 text-right">
                                                <button
                                                    onClick={() => onRemove(idx)}
                                                    className="p-3 hover:bg-red-50 text-gray-300 hover:text-red-500 rounded-full transition-colors"
                                                    title="Remove Image"
                                                >
                                                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor" className="w-5 h-5">
                                                        <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                                                    </svg>
                                                </button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                )}
                {viewMode === 'slider' && images.length >= 2 && (
                    <div className="glass-panel rounded-3xl p-6 animate-fade-in">
                        <div className="flex flex-col sm:flex-row gap-6 mb-8 justify-center items-center">
                            <div className="p-4 bg-emerald-50/50 rounded-2xl border border-emerald-100 backdrop-blur-sm">
                                <label className="text-sm font-bold text-emerald-800 uppercase tracking-wider mb-2 block">Left Image</label>
                                <select
                                    value={comparisonIndices[0]}
                                    onChange={(e) => setComparisonIndices([Number(e.target.value), comparisonIndices[1]])}
                                    className="bg-white border-0 rounded-xl py-3 px-5 shadow-sm text-base font-medium focus:ring-2 focus:ring-emerald-500 min-w-[240px]"
                                >
                                    {images.map((img, i) => (
                                        <option key={i} value={i} disabled={i === comparisonIndices[1]}>{img.file.name}</option>
                                    ))}
                                </select>
                            </div>

                            <div className="text-3xl font-black text-gray-300">VS</div>

                            <div className="p-4 bg-sky-50/50 rounded-2xl border border-sky-100 backdrop-blur-sm">
                                <label className="text-sm font-bold text-sky-800 uppercase tracking-wider mb-2 block">Right Image</label>
                                <select
                                    value={comparisonIndices[1]}
                                    onChange={(e) => setComparisonIndices([comparisonIndices[0], Number(e.target.value)])}
                                    className="bg-white border-0 rounded-xl py-3 px-5 shadow-sm text-base font-medium focus:ring-2 focus:ring-sky-500 min-w-[240px]"
                                >
                                    {images.map((img, i) => (
                                        <option key={i} value={i} disabled={i === comparisonIndices[0]}>{img.file.name}</option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        <ImageComparisonSlider
                            leftImage={images[comparisonIndices[0]]}
                            rightImage={images[comparisonIndices[1]]}
                        />
                    </div>
                )}
            </div>
        </div>
    );
}
