export const TARGET_NAMES = ['Dry_Green_g', 'Dry_Dead_g', 'Dry_Clover_g', 'GDM_g', 'Dry_Total_g'];

export const TARGET_METADATA: Record<string, { weight: number; description: string; color: string; info: string }> = {
  Dry_Total_g: {
    weight: 0.5,
    description: 'Total Dry Biomass',
    color: 'bg-blue-100 text-blue-800 border-blue-300',
    info: 'Total amount of plant matter after removing moisture. This is the primary indicator of pasture yield and availability.'
  },
  GDM_g: {
    weight: 0.2,
    description: 'Green Dry Matter',
    color: 'bg-green-100 text-green-800 border-green-300',
    info: 'The digestible, high-quality portion of the pasture that is green and dried. Essential for calculating feed intake.'
  },
  Dry_Green_g: {
    weight: 0.1,
    description: 'Dry Green Vegetation',
    color: 'bg-emerald-100 text-emerald-800 border-emerald-300',
    info: 'The weight of living green vegetation after drying. Indicates the actively growing component of the pasture.'
  },
  Dry_Dead_g: {
    weight: 0.1,
    description: 'Dry Dead Material',
    color: 'bg-amber-100 text-amber-800 border-amber-300',
    info: 'The weight of senescent or dead plant material. Has lower nutritional value but contributes to total cover.'
  },
  Dry_Clover_g: {
    weight: 0.1,
    description: 'Dry Clover Biomass',
    color: 'bg-purple-100 text-purple-800 border-purple-300',
    info: 'The high-protein legume component. Clover drives production through nitrogen fixation and high digestibility.'
  }
};
