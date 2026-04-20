'use client';

import { ReactCompareSlider, ReactCompareSliderImage } from 'react-compare-slider';
import Tooltip, { InfoIcon } from './Tooltip';
import { ImagePrediction } from '../types';

interface ImageComparisonSliderProps {
    leftImage: ImagePrediction;
    rightImage: ImagePrediction;
}

export default function ImageComparisonSlider({
    leftImage,
    rightImage,
}: ImageComparisonSliderProps) {
    return (
        <div className="flex flex-col gap-6">
            <div className="relative rounded-2xl overflow-hidden border border-white/50 shadow-lg">
                <ReactCompareSlider
                    itemOne={
                        <div className="relative w-full h-full bg-gray-50">
                            <ReactCompareSliderImage
                                src={leftImage.previewUrl}
                                alt={leftImage.file.name}
                                className="object-cover w-full h-full"
                            />
                            <div className="absolute top-4 left-4 bg-black/60 backdrop-blur-md text-white px-3 py-1 rounded-full text-sm font-bold shadow-lg">
                                {leftImage.file.name}
                            </div>
                        </div>
                    }
                    itemTwo={
                        <div className="relative w-full h-full bg-gray-50">
                            <ReactCompareSliderImage
                                src={rightImage.previewUrl}
                                alt={rightImage.file.name}
                                className="object-cover w-full h-full"
                            />
                            <div className="absolute top-4 right-4 bg-black/60 backdrop-blur-md text-white px-3 py-1 rounded-full text-sm font-bold shadow-lg">
                                {rightImage.file.name}
                            </div>
                        </div>
                    }
                    position={50}
                    className="h-[500px]"
                />
            </div>

            {(leftImage.predictions || rightImage.predictions) && (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    <div className="glass-card rounded-2xl p-6">
                        <div className="flex items-center gap-2 mb-4 pb-2 border-b border-gray-100">
                            <div className="w-3 h-3 rounded-full bg-emerald-500"></div>
                            <span className="text-base font-bold text-gray-700 truncate">{leftImage.file.name}</span>
                        </div>
                        {leftImage.predictions ? (
                            <div className="space-y-4">
                                {leftImage.predictions.map((pred) => (
                                    <div key={pred.name} className="flex justify-between items-center text-base">
                                        <div className="flex items-center gap-1 text-gray-500">
                                            {pred.name.replace('_g', '').replace(/_/g, ' ')}
                                            {pred.info && (
                                                <Tooltip content={pred.info}>
                                                    <InfoIcon className="w-4 h-4 text-gray-400 hover:text-gray-600 cursor-help" />
                                                </Tooltip>
                                            )}
                                        </div>
                                        <span className="font-bold text-gray-800">{pred.value.toFixed(1)}g</span>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="text-center py-8 text-gray-400 text-sm italic">Not analyzed yet</div>
                        )}
                    </div>

                    <div className="glass-card rounded-2xl p-6 bg-gradient-to-b from-blue-50/50 to-white">
                        <h4 className="text-center text-sm font-bold uppercase tracking-wider text-blue-800 mb-6 opacity-70">Difference Analysis</h4>

                        {leftImage.predictions && rightImage.predictions ? (
                            <div className="space-y-4">
                                {leftImage.predictions.map((leftPred) => {
                                    const rightPred = rightImage.predictions?.find(p => p.name === leftPred.name);
                                    if (!rightPred) return null;

                                    const diff = rightPred.value - leftPred.value;
                                    const isPositive = diff > 0;

                                    return (
                                        <div key={leftPred.name} className="flex justify-between items-center text-base border-b border-blue-50 pb-2 last:border-0">
                                            <span className="text-sm text-gray-500 font-medium">
                                                {leftPred.name.replace('_g', '').replace('Dry', '').replace(/_/g, '')}
                                            </span>
                                            <div className={`flex items-center gap-1 font-bold ${isPositive ? 'text-green-600' : diff < 0 ? 'text-red-500' : 'text-gray-400'}`}>
                                                <span>{isPositive ? '+' : ''}{diff.toFixed(1)}</span>
                                                <span className={`text-xs px-2 py-0.5 rounded-md bg-opacity-10 ${isPositive ? 'bg-green-500' : 'bg-red-500'}`}>
                                                    g
                                                </span>
                                            </div>
                                        </div>
                                    )
                                })}
                            </div>
                        ) : (
                            <div className="h-full flex items-center justify-center text-sm text-blue-300 text-center">
                                Both images need analysis
                            </div>
                        )}
                    </div>

                    <div className="glass-card rounded-2xl p-6">
                        <div className="flex items-center gap-2 mb-4 pb-2 border-b border-gray-100">
                            <div className="w-3 h-3 rounded-full bg-sky-500"></div>
                            <span className="text-base font-bold text-gray-700 truncate">{rightImage.file.name}</span>
                        </div>
                        {rightImage.predictions ? (
                            <div className="space-y-4">
                                {rightImage.predictions.map((pred) => (
                                    <div key={pred.name} className="flex justify-between items-center text-base">
                                        <div className="flex items-center gap-1 text-gray-500">
                                            {pred.name.replace('_g', '').replace(/_/g, ' ')}
                                            {pred.info && (
                                                <Tooltip content={pred.info}>
                                                    <InfoIcon className="w-4 h-4 text-gray-400 hover:text-gray-600 cursor-help" />
                                                </Tooltip>
                                            )}
                                        </div>
                                        <span className="font-bold text-gray-800">{pred.value.toFixed(1)}g</span>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="text-center py-8 text-gray-400 text-sm italic">Not analyzed yet</div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
