// Export the active sequence (Match Source, high bitrate). Edit OUT before running. Premiere is busy for ~1-2 min.
var OUT='D:/path/to/project/base.mp4';
var s=app.project.activeSequence;
var pre=new File('C:/Program Files/Adobe/Adobe Premiere Pro 2026/MediaIO/systempresets/3F3F3F3F_4D6F6F56/H264 Match Source - High bitrate.epr').fsName;
'done:'+s.exportAsMediaDirect(new File(OUT).fsName,pre,0);
