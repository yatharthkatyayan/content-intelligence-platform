import React from 'react';
import {Still} from 'remotion';
import {RunZombieStill} from './run-zombie-still';

export const StickmanRoot: React.FC = () => (
  <Still id="RunZombieStill" component={RunZombieStill} width={1080} height={1920} />
);
