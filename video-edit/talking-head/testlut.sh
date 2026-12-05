# $1 input video, $2 time, $3 lut, $4 out
ffmpeg -v error -y -ss $2 -i $1 -frames:v 1 -vf "scale=540:960:in_range=tv:in_color_matrix=bt709:flags=bicubic,format=gbrpf32le,lut3d=$3:interp=tetrahedral,scale=out_range=pc,format=rgb24" $4
