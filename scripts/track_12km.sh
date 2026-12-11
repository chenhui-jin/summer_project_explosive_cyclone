## --------------------- TempestExtremes --------------------- ##
echo "TE tracking: experiment=${experiment}"

##  STEP 0 ----- specify directories for tracking
LPS_indir=/g/data/if69/cj0591/summer_project_explosive_cyclone/data/derived/tracking/txt
LPS_outdir=/g/data/if69/cj0591/summer_project_explosive_cyclone/data/derived/tracking/txt
LPS_csvdir=/g/data/if69/cj0591/summer_project_explosive_cyclone/data/derived/tracking/csv
LPS_TC_temp=/g/data/if69/cj0591/summer_project_explosive_cyclone/data/derived/tracking/tmp
log_dir=/g/data/if69/cj0591/summer_project_explosive_cyclone/data/derived/tracking/log

##  STEP 1 ----- create list of input and output files ----- STEP 1 ##
if [ -f ${LPS_indir}"/detectNode_1hr_input.txt" ]; then
    rm ${LPS_indir}/detectNode_1hr_input.txt
fi

if [ -f ${LPS_outdir}"/detectNode_1hr_output.txt" ]; then
    rm ${LPS_outdir}/detectNode_1hr_output.txt
fi

# Specify the input mean sea level pressure
mslfile=/g/data/if69/cj0591/summer_project_explosive_cyclone/data/derived/tracking/netcdf/msl_12km_0p25.nc
echo "Input msl: $mslfile"
echo "$mslfile" >> ${LPS_indir}/detectNode_1hr_input.txt
echo "${LPS_TC_temp}/detectNode_output_1hr.txt" >> ${LPS_outdir}/detectNode_1hr_output.txt

##  STEP 2 ----- detectNode ----- STEP 2 ##
TEMPESTEXTREMESDIR='/g/data/gb02/public/tools/Wx/tempestextremes/bin' # Centre's toolkit Wx
inputfile="${LPS_indir}/detectNode_1hr_input.txt"
outputfile="${LPS_outdir}/detectNode_1hr_output.txt"

# 1-hour detection
$TEMPESTEXTREMESDIR/DetectNodes \
--in_data_list $inputfile \
--out_file_list $outputfile \
--searchbymin msl \
--closedcontourcmd "msl,10,5.5,0" \
--mergedist 1.5 \
--outputcmd "msl,min,0;msl,posclosedcontour,2.0,0;msl,posclosedcontour,5.5,0" \
--latname "latitude" --lonname "longitude" \
--regional \
--minlat -45 --maxlat -30 --minlon 100 --maxlon 150 \
--logdir "$log_dir"

##  STEP 3 ----- stitchNode ----- STEP 3 ##
inputfile="${LPS_outdir}/detectNode_1hr_output.txt"
outputfile="${LPS_csvdir}/track_12km_0p25.csv"

$TEMPESTEXTREMESDIR/StitchNodes \
--in_list $inputfile \
--out $outputfile \
--in_fmt "lon,lat,MSLP,MSLPCC20,MSLPCC55" \
--range 1.4 \
--mintime "30h" \
--maxgap "4h" \
--time_end "2016-09-29 18:00:00" \
--threshold "MSLPCC55,>=,100.0,7" \
--out_file_format "csv"

echo "Saved: $outputfile"
echo "Created: $(date '+%Y-%m-%d %H:%M:%S %Z')"

#rm -f "$log_dir"/*
#rm -f "$LPS_outdir"/*
#rm -f "$LPS_TC_temp"/*