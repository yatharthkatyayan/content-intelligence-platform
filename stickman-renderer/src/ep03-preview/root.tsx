import React from 'react';
import {Composition} from 'remotion';
import {Episode03Preview30} from './video';
import {Episode03Preview30V3} from './v3';

export const RemotionRoot: React.FC = () => (
  <>
  <Composition
    id="EuropeGroupChatPreview30"
    component={Episode03Preview30}
    fps={30}
    width={1920}
    height={1080}
    durationInFrames={900}
  />
  <Composition id="EuropeGroupChatPreview30V3" component={Episode03Preview30V3} fps={30} width={1920} height={1080} durationInFrames={900}/>
  </>
);
