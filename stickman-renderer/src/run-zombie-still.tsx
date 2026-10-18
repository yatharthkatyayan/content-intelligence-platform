import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';

/** The same approved traced SVG used by the CPU-only static server. */
export const RunZombieStill: React.FC = () => (
  <AbsoluteFill style={{backgroundColor:'#fdfdfb'}}>
    <Img src={staticFile('run-approved.svg')}
      style={{width:'100%',height:'100%',objectFit:'contain'}} />
  </AbsoluteFill>
);
