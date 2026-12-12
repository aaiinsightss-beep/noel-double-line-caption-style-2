// Print the active sequence: name, end (ticks), size, every clip per track with start-end and a [OFF] mark on disabled clips.
// A disabled b-roll clip does NOT show in the export: leave it out of project.json "broll_clips" (5280 Ad 1: V3 9.968 + 11.220).
// usage: python pr.py premiere_info.jsx 30
var s=app.project.activeSequence; var o=[s.name, 'end '+(s.end/254016000000).toFixed(6)+' s', s.frameSizeHorizontal+'x'+s.frameSizeVertical];
for(var i=0;i<s.videoTracks.numTracks;i++){var t=s.videoTracks[i];var a=[];for(var j=0;j<t.clips.numItems;j++){var c=t.clips[j];a.push(c.name+'@'+c.start.seconds.toFixed(3)+'-'+c.end.seconds.toFixed(3)+(c.disabled?' [OFF]':''));}o.push('V'+(i+1)+': '+a.join(' | '));}
for(var i=0;i<s.audioTracks.numTracks;i++){var t=s.audioTracks[i];var a=[];for(var j=0;j<t.clips.numItems;j++){var c=t.clips[j];a.push(c.name+'@'+c.start.seconds.toFixed(3)+'-'+c.end.seconds.toFixed(3));}o.push('A'+(i+1)+': '+a.join(' | '));}
o.join('\n');
