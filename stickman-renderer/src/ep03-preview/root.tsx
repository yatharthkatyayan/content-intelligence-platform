import React from 'react';
import {Composition} from 'remotion';
import {Episode03Preview30} from './video';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="EuropeGroupChatPreview30"
    component={Episode03Preview30}
    fps={30}
    width={1920}
    height={1080}
    durationInFrames={900}
  />
);
