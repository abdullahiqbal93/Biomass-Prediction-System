'use client';

import Tooltip, { InfoIcon } from './Tooltip';

interface StatCardProps {
    label: string;
    value: number;
    unit?: string;
    weight: number;
    description: string;
    colorClass: string;
    info?: string;
    isPrimary?: boolean;
}

export default function StatCard({
    label,
    value,
    unit = 'g',
    weight,
    description,
    colorClass,
    info,
    isPrimary = false
}: StatCardProps) {
    return (
        <div className={`
      relative rounded-2xl p-6 transition-all duration-300 hover:-translate-y-1 hover:z-20 focus-within:z-20
      ${isPrimary
                ? 'glass-card bg-gradient-to-br from-white to-emerald-50 border-emerald-200 shadow-emerald-100'
                : 'glass-card bg-white hover:bg-gray-50'
            }
    `}>
            <div className="flex justify-between items-start mb-3">
                <span className={`
          text-sm font-bold px-3 py-1 rounded-full uppercase tracking-wider
          ${isPrimary ? 'bg-emerald-100 text-emerald-800' : 'bg-gray-100 text-gray-600'}
        `}>
                    {(weight * 100).toFixed(0)}% Weight
                </span>
                {info && (
                    <Tooltip content={info}>
                        <button className="text-gray-400 hover:text-gray-600 transition-colors p-1">
                            <InfoIcon className="w-5 h-5" />
                        </button>
                    </Tooltip>
                )}
            </div>

            <h3 className="text-base font-medium text-gray-500 mb-1">{description}</h3>
            <div className="flex items-baseline space-x-2">
                <span className={`text-4xl font-bold tracking-tight ${isPrimary ? 'text-emerald-900' : 'text-gray-800'}`}>
                    {value.toFixed(1)}
                </span>
                <span className="text-base text-gray-400 font-medium">{unit}</span>
            </div>

            <div className="mt-5 pt-4 border-t border-gray-100 flex items-center justify-between text-sm text-gray-400">
                <div className="flex items-center space-x-2">
                    <div className={`w-3 h-3 rounded-full ${colorClass.split(' ')[0].replace('bg-', 'bg-')}`}></div>
                    <span>{label}</span>
                </div>
            </div>
        </div>
    );
}
