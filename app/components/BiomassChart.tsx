'use client';

import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { BiomassTarget } from '../types';

interface BiomassChartProps {
    predictions: BiomassTarget[];
}

const COLORS: Record<string, string> = {
    Dry_Green_g: '#10b981',
    Dry_Dead_g: '#f59e0b',
    Dry_Clover_g: '#8b5cf6',
};

const READABLE_NAMES: Record<string, string> = {
    Dry_Green_g: 'Green Veg',
    Dry_Dead_g: 'Dead Material',
    Dry_Clover_g: 'Clover',
};

export default function BiomassChart({ predictions }: BiomassChartProps) {
    const data = predictions
        .filter(p => ['Dry_Green_g', 'Dry_Dead_g', 'Dry_Clover_g'].includes(p.name))
        .map(p => ({
            name: READABLE_NAMES[p.name] || p.name,
            value: p.value,
            originalName: p.name
        }));

    return (
        <div className="w-full h-[250px]">
            <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                    <Pie
                        data={data}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={80}
                        paddingAngle={5}
                        dataKey="value"
                    >
                        {data.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[entry.originalName] || '#cccccc'} stroke="none" />
                        ))}
                    </Pie>
                    <Tooltip
                        formatter={(value: number | undefined) => [`${(value ?? 0).toFixed(1)}g`, 'Weight']}
                        contentStyle={{
                            borderRadius: '12px',
                            border: 'none',
                            boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                            backgroundColor: 'rgba(255, 255, 255, 0.95)'
                        }}
                    />
                    <Legend
                        verticalAlign="bottom"
                        height={36}
                        formatter={(value) => <span className="text-sm font-medium text-gray-600 ml-1">{value}</span>}
                    />
                </PieChart>
            </ResponsiveContainer>
        </div>
    );
}
