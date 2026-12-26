import React from 'react';
import {registerRoot,Composition,AbsoluteFill,Img,staticFile,useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {Lottie} from '@remotion/lottie';
import {TransitionSeries,linearTiming} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
const dot={v:'5.7.4',fr:30,ip:0,op:150,w:32,h:32,assets:[],layers:[{ty:1,ind:1,sw:20,sh:20,sc:'#72ffe1',ks:{o:{k:100},p:{k:[16,16,0]},a:{k:[10,10,0]},s:{k:[100,100,100]},r:{k:45}},ip:0,op:150,st:0,sr:1}]};
function Film(){const t=useCurrentFrame()*Math.PI/75;return <AbsoluteFill style={{background:'radial-gradient(ellipse at center,#183251,#050d1c)',color:'white',fontFamily:'DejaVu Sans'}}>
<div style={{position:'absolute',left:100,top:85,display:'flex',gap:22,fontSize:26,letterSpacing:7}}><Lottie style={{width:32,height:32}} animationData={dot}/>QUỸ ĐẠO / 04</div>
<Img src={staticFile('ring.png')} style={{position:'absolute',width:810,left:555,top:80,transform:`rotate(${10*Math.sin(t)}deg)`}}/>
<div style={{position:'absolute',left:800,top:325}}><ThreeCanvas width={320} height={320} camera={{position:[0,0,4],fov:45}}><ambientLight intensity={0.55}/><directionalLight position={[3,4,2]} intensity={3}/><mesh rotation={[t,t,0]}><icosahedronGeometry args={[1.05,0]}/><meshStandardMaterial flatShading color="#24dfcf"/></mesh></ThreeCanvas></div>
<TransitionSeries><TransitionSeries.Sequence durationInFrames={82}><div style={{position:'absolute',right:100,top:85,fontSize:26}}>01 / ÁNH SÁNG</div></TransitionSeries.Sequence><TransitionSeries.Transition timing={linearTiming({durationInFrames:14})} presentation={fade()}/><TransitionSeries.Sequence durationInFrames={82}><div style={{position:'absolute',right:100,top:85,fontSize:26}}>02 / HÌNH KHỐI</div></TransitionSeries.Sequence></TransitionSeries>
</AbsoluteFill>}
registerRoot(()=> <Composition id="Orbit" component={Film} width={1920} height={1080} fps={30} durationInFrames={150}/>);
