

variables=(prcp tmax tmin)

dwnscaled=(DBCCA_Daymet RegCM_Daymet)


regcmcase=( \
    ACCESS-CM2_ssp585_r1i1p1f1_RegCM_Daymet \
    CNRM-ESM2-1_ssp585_r1i1p1f2_RegCM_Daymet \
    MRI-ESM2-0_ssp585_r1i1p1f1_RegCM_Daymet \
    BCC-CSM2-MR_ssp585_r1i1p1f1_RegCM_Daymet \
    MPI-ESM1-2-HR_ssp585_r1i1p1f1_RegCM_Daymet \
    NorESM2-MM_ssp585_r1i1p1f1_RegCM_Daymet )

dbccacase=( \
    ACCESS-CM2_ssp585_r1i1p1f1_DBCCA_Daymet \
    CNRM-ESM2-1_ssp585_r1i1p1f2_DBCCA_Daymet \
    MRI-ESM2-0_ssp585_r1i1p1f1_DBCCA_Daymet \
    BCC-CSM2-MR_ssp585_r1i1p1f1_DBCCA_Daymet \
    MPI-ESM1-2-HR_ssp585_r1i1p1f1_DBCCA_Daymet \
    NorESM2-MM_ssp585_r1i1p1f1_DBCCA_Daymet )

sourceids=( \
    ACCESS-CM2 \
    CNRM-ESM2-1 \
    MRI-ESM2-0 \
    BCC-CSM2-MR \
    MPI-ESM1-2-HR \
    NorESM2-MM )




#parallel --sshloginfile nodelist -j1 \
#  "cd /ccs/home/mxu/scratch_cli137/mxu/hydro/wk/ && \
#   source ../ilamb3/.venv/bin/activate && \
#   python run_hydro.py {} > {}.log 2>&1" \
#  ::: hydro.yaml.prcp hydro.yaml.tmax hydro.yaml.tmin


for var in ${variables[@]}; do
    var_list+="hydro.yaml.${var} "
done

for sid in ${sourceids[@]}; do
    sid_list+="${sid} "
done

echo $var_list
echo $sid_list


srun hostname > nodelist

# 36 jobs
# 6 nodes and 6 jobs per node okay
parallel --sshloginfile nodelist -j6 \
  "cd /ccs/home/mxu/scratch_cli137/mxu/hydro/wk/ && \
   source ../ilamb3/.venv/bin/activate && \
   export HDF5_USE_FILE_LOCKING=FALSE && \
   export NETCDF4_DISABLE_PTHREADS=1 && \
   export OMP_NUM_THREADS=1 && \
   export MPLBACKEND=Agg && \
   python run_hydro.py {1} {2} {3} > {1}_{2}_{3}.log 2>&1" \
  ::: $var_list \
  ::: $sid_list \
  ::: DBCCA
