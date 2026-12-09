#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu May 31 2022

@authors: ricardo, tabea, paul
"""
import sys
import tools.EnergyCell as ec
import tools.evaluation.EvaluationAllCases as EvaAllCases
import tools.economics.Economics as Economics

import time

import multiprocessing as mp
import concurrent.futures

##########################################
### Define timescope and timestepwidth ###
time_scope = { 'start_time' : '2017-05-30 00:00:00+01:00',
               'end_time'   : '2017-05-31 00:00:00+01:00',
               't_freq'     : '1T',
             }
'''time_scope = { 'start_time' : '2017-01-02 00:00:00+01:00',
               'end_time'   : '2017-01-03 00:00:00+01:00',
               't_freq'     : '10T',
             }'''
time_scope = { 'start_time' : '2017-06-01 06:00:00+02:00',
               'end_time'   : '2017-06-02 14:00:00+02:00',
               't_freq'     : '10T'
             }
time_scope_year = { 'start_time' : '2017-01-01 00:00:00+01:00',
                    'end_time'   : '2017-12-31 23:59:00+01:00',
                    't_freq'     : '1T'
                  }

time_scope_year = { 'start_time' : '2017-01-01 00:00:00+00:00',
                    'end_time'   : '2018-01-01 00:00:00+00:00',
                    't_freq'     : '1D'
                  }

time_scope_year = { 'start_time' : '2017-01-01 00:00:00+00:00',
                    'end_time'   : '2018-01-01 00:00:00+00:00',
                    't_freq'     : '1H'
                  }

# timescopes to examine

time_scope_winter = { 'start_time' : '2017-01-03 00:00:00+01:00',
                      'end_time'   : '2017-01-10 00:00:00+01:00',
                      't_freq'     : '1T',
                      'name'       : 'winter'
                    }


time_scope_summer = { 'start_time' : '2017-05-27 00:00:00+02:00',
                      'end_time'   : '2017-06-03 00:00:00+02:00',
                      't_freq'     : '1T',
                      'name'       : 'summer'
                    }

time_scope_autumn = { 'start_time' : '2017-10-20 00:00:00+02:00',
                      'end_time'   : '2017-10-27 00:00:00+02:00',
                      't_freq'     : '1T',
                      'name'       : 'autumn'
                    }

time_scope_spring = { 'start_time' : '2017-03-05 00:00:00+01:00',
                      'end_time'   : '2017-03-12 00:00:00+01:00',
                      't_freq'     : '1T',
                      'name'       : 'spring'
                    }

time_scope_all_seasons = [
                      time_scope_spring,
                      time_scope_summer,
                      time_scope_autumn,
                      time_scope_winter
                      ]

# Seasons long
'''
time_scope_winter = { 'start_time' : '2017-01-01 00:00:00+01:00',
                      'end_time'   : '2017-03-31 00:00:00+01:00',
                      't_freq'     : '15T',
                      'name'       : 'winter'
                    }


time_scope_summer = { 'start_time' : '2017-07-01 00:00:00+02:00',
                      'end_time'   : '2017-09-30 00:00:00+02:00',
                      't_freq'     : '15T',
                      'name'       : 'summer'
                    }

time_scope_autumn = { 'start_time' : '2017-10-01 00:00:00+02:00',
                      'end_time'   : '2017-12-31 00:00:00+02:00',
                      't_freq'     : '15T',
                      'name'       : 'autumn'
                    }

time_scope_spring = { 'start_time' : '2017-04-01 00:00:00+01:00',
                      'end_time'   : '2017-06-30 00:00:00+01:00',
                      't_freq'     : '15T',
                      'name'       : 'spring'
                    }

time_scope_all_seasons = [
                      time_scope_spring,
                      time_scope_summer,
                      time_scope_autumn,
                      time_scope_winter
                      ]
'''
time_scope = time_scope
###########################################

#######################
### Define scenario ###
# First number:
## 1: conventional, 2: full-electrified
## 3: maximum pv-expantion, 4: full-electrified and maximum pv-expansion
## 6: battery storage systems, 7: smart consumers, 8: battery storage systems and smart consumers
## 9: battery storage systems and smart consumers (adapted BSS sizing)
# Second number: PV
## 0: no PV, 1: Q(U), 2: fix cos(phi), 3: Q(U) Community PV at LV-Busbar,
## 4: fix cos(phi) Community PV at LV-Busbar
# Third number: BSS
## 0: no BSS, 1: direct, 2: Household-oriented feed-in damping, 3: Grid-oriented feed-in damping
## 4: Grid-oriented feed-in damping Community BSS at LV-Busbar,
## 5: Grid-oriented feed-in damping Community BSS in feeder,
## 6: direct Community BSS at LV-Busbar
## 7: direct (independent sizing), 8: Household-oriented feed-in damping (independent sizing),
## 9: Grid-oriented feed-in damping (independent sizing)
## 10: Grid-oriented feed-in damping Community BSS at LV-Busbar (independent sizing),
## 11: Grid-oriented feed-in damping Community BSS in feeder (independent sizing),
## 12: direct Community BSS at LV-Busbar (independent sizing)
## 13: Community-oriented feed-in damping at LV-Busbar #ToDO: to be implemented
## 14: Community-oriented feed-in damping at LV-Busbar (independent sizing)
# Fourth number: HP
## 0: no HP, 1: direct, 2: Household-oriented feed-in damping, 3: Grid-oriented feed-in damping
## 4: evu-lock (EnWG §14a),
## 5: residual-load-driven
# Fifth number: EV
## 0: no EV, 1: direct, 2: Household-oriented feed-in damping, 3: Grid-oriented feed-in damping
# Sixth number: Curtailment
## 0: No Curtailment, 1: Curtailed Operation (residualload oriented)
# Seventh number: Grid Reinforcement
## 0: No Grid Reinforcement, 1: Grid Reinforcement
scenario = [
  6, # scenario number, 1-8 #4#6
  2, # PV, 0-4
  1, # BSS, 0-6 #0
  1, # HP, 0-5
  1, # EV, 0-3
  0, # Curtailment, 0/1
  0  # Grid reinforcement, 0/1
]
#ToDo: scenario = [8,2,0,1,1,0,0] does not converge. Why?
#######################

###########################
### Controller parameter ###
control_parameter = {
  'PV_cos_phi' : .9,
  'PV_shared_nominal_power' : 1000, # [kW] only relevant for pv options 3 and 4 (shared PV at LVBB)
  'PV_shared_orientation' : 180, # only relevant for pv options 3 and 4 (shared PV at LVBB)
  'PV_shared_installed_power_scaling' : 1, # only relevant for pv options 3 and 4 (shared PV at LVBB); 1: south orientation (one side), 2: east-west-orientation (two sides))
  'BSS_capacity': 0.75, # [MWh] # only relevant for scenarios with independent BSS sizing
  'BSS_efficiency_AC2Bat' : 0.953,
  'BSS_efficiency_Bat2AC' : 0.955,
  'BSS_efficiency_storage' : 0.959,
  'BSS_start_soc_percent_winter' : 25,
  'BSS_start_soc_percent_summer' : 75,
  'BSS_start_soc_percent'        : 50,
  'BSS_sizing_factor_power_to_capacity' : .75,
  'BSS_sizing_factor_bss_to_pv' : .75,
  'BSS_soc_reserve_percent_winter' : 20,
  'EV_usable_c_bat' : 100,
  'EV_start_soc' : 100,
  'EV_charging_power' : .011,     # in MW
  'EV_charging_efficiency' : .9,  # 0-1
  'EV_direct_charge_limit' : 80,  # in %
  'EV_linear_charge_limit' : 90,
  'EV_linear_charge_limit_summer' : 80,
  'HP_cos_phi' : 1,
  'HP_t_sink' : 45,
  'HP_t_ground_source' : 8,
  'HP_TES_max_capacity_mwh' : .0325,
  'HP_building_capacity_mwh' : .014,
  'HP_TES_start_soc' : .5, # 0-1
  'HP_TES_start_soc_winter' : 0.25, # 0-1
  'HP_TES_start_soc_summer' : 0.75, # 0-1
  'HP_TES_loss_per_s' : 0.04 / 86400,   #4% per day / 86400
  'HP_max_p_kw': 0.012, # in MW
  'HP_upper_TES_reserve': 1., # default = 1
  'HP_lower_TES_reserve': 0., # default = 0 
  'HP_upper_TES_reserve_summer': .5, # default = 1
  'HP_lower_TES_reserve_winter': .1, # default = 0
  'EC_size': 99,
  'EC_demografic_category': 'rural', #rural/suburban/urban, only relevant for simulations without power flow analysis    #umbenennen?
}

data_parameter = {
    'HH_number_profiles': 74 # default = 74 ? #ToDO
}
#System Sizes for Sizing Analysis --> not always needed
system_sizes = {
    'PV_shared_nominal_power_list': [375], # [kW], only relevant for pv options 3 and 4 (shared PV at LVBB)
    'BSS_capacity_list': [0.0,0.187,0.25,0.281,0.375] # [MWh], only relevant for scenarios with independent BSS sizing
}
############################

######################
### Define network ###
net_name = ["kerber_rural_1", #0
            "kerber_rural_2", #1
            "kerber_rural_3", #2
            "kerber_rural_4",  #3
            "kerber_village",  #4
            "kerber_suburb_1", #5
            "kerber_suburb_2",  #6
            "simbench_rural_1", #7
            "simbench_rural_2", #8
            "simbench_rural_3", #9
            "simbench_suburb_4", #10
            "simbench_suburb_5", #11
            "simbench_urban_6",  #12
            "test_net_one_load_branch", #13
            "test_net_n_load_branch",  #14
            None]  #15
# define net number
net_number = 15
# decide if grid_analysis should be conducted:
grid_analysis = False
######################

#############################
### Run Single Simulation ###
def run_single_simulation():
  start = time.perf_counter()

  # Initialize EnergyCell

  # vor Umstrukturierung:
  '''e = ec.EnergyCell(net_name = net_name[net_number],
                    scenario = scenario,
                    control_parameter = control_parameter,
                    time_scope = time_scope,
                    save_full_data = True, 		 	    # default: False
                    verbose = True,        		 		# default: False
                    grid_reinforce_dev_mode = False) 	# default: False'''

  # nach Umstrukturierung:
  e = ec.EnergyCell(net_name=net_name[net_number],
                    scenario=scenario,
                    control_parameter=control_parameter,
                    data_parameter=data_parameter,
                    time_scope=time_scope,
                    save_full_data=True,  # default: False
                    verbose=True,  # default: False
                    grid_reinforce_dev_mode=False, # default: False
                    grid_analysis=grid_analysis, # default: True
                    state_system_sizing=False)  # default: False

  '''# create pickle file for dict e.grid.net (only needed for creating tests)
  pp.to_pickle(e.grid.net, 'networks/' + net_name[net_number] + '_' + str(scenario) + '.p')'''

  # Run powerflow or energy balance calculations
  e.run_pf_timeseries(grid_analysis=grid_analysis) # default: True
  #

  '''# Plot Testing Environment
  e = ec.EnergyCell_Plot(net_name = net_name[net_number],
                         scenario = scenario,
                         control_parameter = control_parameter,
                         time_scope = time_scope,
                         save_full_data = False, 		 	    # default: False
                         verbose = True,        		 		# default: False
                         grid_reinforce_dev_mode = False) 	    # default: False'''

  # Initialize Evaluation # geht nicht, wenn kein Powerflow
  e.initiate_evaluation()

  res_dict_energy = e.eva.calculate_relevant_outputdata(grid_analysis=grid_analysis) #dict is needed for tests
  if grid_analysis == True:
    print(grid_analysis)
    res_dict_net_problems = e.eva.calculate_net_problems() #dict is needed for tests
  else:
    res_dict_net_problems = None

  '''
  # create pickle files of result dictonaries (only needed for creating tests)
  tt.compress_pickle(
        'networks/' + net_name[net_number] + '_' + str(scenario) + '_res_dict_energy.pbz2',
        res_dict_energy)
  tt.compress_pickle(
      'networks/' + net_name[net_number] + '_' + str(scenario) + '_res_dict_network.pbz2',
      res_dict_net_problems)
  '''

  e.eva.plot_residualload(add_curtail=True, add_losses=False)

  finish = time.perf_counter()  # neu
  print(f'Finished in {round(finish - start, 2)} s')  # neu

  # return of e, res_dict_energy and res_dict_net_problems needed for conducting tests
  return (e, res_dict_energy, res_dict_net_problems)
  #e.eva.plot_residualload_scenario_1(add_curtail=False, add_losses=False)
  #e.eva.plot_residualload_scenario_2(add_curtail=True, add_losses=False)
  #e.eva.plot_residualload_scenario_3(add_curtail=True, add_losses=False)
  #e.eva.plot_residualload_scenario_4(add_curtail=True, add_losses=False)
  #e.eva.plot_residualload_scenario_6(add_curtail=True, add_losses=False)
  #e.eva.plot_residualload_scenario_7(add_curtail=True, add_losses=False)
  #e.eva.plot_residualload_scenario_8(add_curtail=True, add_losses=False)
  #e.eva.plot_ev_soc()
  #e.eva.plot_generation_consumption_as_heat_map()
  #e.eva.plot_grid_parameter_as_heat_map()
  #e.eva.plot_colorbar_seaborn()
  #e.eva.plot_grid_issus_over_power()
  #e.eva.plot_grid_issus_over_time()
  #e.eva.plot_grid_issus_over_time_single_node()
  #e.eva.plot_pv_active_power()
  #e.eva.plot_pv_reactive_power()
  #e.eva.plot_hp_soc()
  #e.eva.plot_hp_cop()
  #e.eva.plot_hp_active_power()
  #e.eva.plot_hp_eva_th()
  #e.eva.plot_bss_active_power()
  #e.eva.plot_soc()
  #e.eva.plot_bss_e_mwh()
  #e.eva.plot_bss_p_mw()
  #e.eva.plot_curtailed_power()
  #e.eva.plot_flex_power()
  #e.eva.plot_grid(time_sample='2017-06-01 12:00:00+02:00')#2017-01-06 12:00:00+02:00
  #e.eva.plot_grid_2() # Baustelle
  #e.eva.plot_grid_3() # Baustelle

  #e.eva.energyflow_on_HH_level() # ??? Ist das nicht bereits ausgelagert?

  #e.eva.plot_test()

  # calculate max, min and balanced residualload weeks. 2017-01-01_2018-01-01_1D/ only!
  #e.eva.calculate_resi_week()

  # Initialize BSS Sizing
  #e.initiate_BSS_sizing()
  #e.bss_sizing.calculate_storage_sizing()
  #e.bss_sizing.bss_sizing_trafo()
  #e.bss_sizing.bss_sizing_line()
  #e.bss_sizing.bss_sizing_voltage()
  #e.bss_sizing.bss_sizing_pv()
  #e.bss_sizing.bss_sizing_fft()
#############################


###############################
### Run Multiple Simulation ###
def run_multiple_simulations(scenarios):
  start = time.perf_counter()
  i = 1
  for time_scope_i in [time_scope_winter, time_scope_summer, time_scope_autumn, time_scope_spring]:
    for net_name_i in [7, 8, 9, 10, 11]:
      for scenario_i in scenarios:
        print(' ')
        print('\33[32m' + 'Durchlauf: ' + str(i) + '\33[0m')
        i += 1
        e = ec.EnergyCell(net_name = net_name[net_name_i],
                          scenario = scenario_i,
                          control_parameter = control_parameter,
                          data_parameter=data_parameter,
                          time_scope = time_scope_i,
                          save_full_data = False, # default: False
                          verbose = False,        # default: False
                          grid_analysis = True, # default: True
                          state_system_sizing = False)  # default: False
        e.run_pf_timeseries()
        #------------
        e.initiate_evaluation()
        e.eva.calculate_relevant_outputdata(grid_analysis=True) #ToDo: Als Parameter in Fkt. übergeben
        #e.eva.calculate_net_problems()
        #-------------

  finish = time.perf_counter()

  print(f'Finished in {round(finish-start, 2)} s')


def run_multiple_simulations_no_grid(scenarios):
  start = time.perf_counter()
  i = 1
  for time_scope_i in [time_scope]:
      for scenario_i in scenarios:
        print(' ')
        print('\33[32m' + 'Durchlauf: ' + str(i) + '\33[0m')
        i += 1
        e = ec.EnergyCell(net_name = net_name[15],
                          scenario = scenario_i,
                          control_parameter = control_parameter,
                          data_parameter=data_parameter,
                          time_scope = time_scope_i,
                          save_full_data = False, # default: False
                          verbose = False,        # default: False
                          grid_analysis = False,  # default: True
                          state_system_sizing=False) # default: False
        #e.run_pf_timeseries()
        e.run_pf_timeseries(grid_analysis=False)
        #------------
        e.initiate_evaluation()
        e.eva.calculate_relevant_outputdata()
        #e.eva.calculate_net_problems()
        #-------------

  finish = time.perf_counter()

  print(f'Finished in {round(finish-start, 2)} s')


def run_multiple_simulations_sizing_analysis(scenarios, system_sizes):
  start = time.perf_counter()
  i = 1
  for time_scope_i in [time_scope]:
      for scenario_i in scenarios: #PV_shared_nominal_power_list'
          for pv_size in system_sizes['PV_shared_nominal_power_list']:
              control_parameter['PV_shared_nominal_power'] = pv_size
              for bss_size in system_sizes['BSS_capacity_list']:
                  control_parameter['BSS_capacity'] = bss_size
                  print(' ')
                  print('\33[32m' + 'Durchlauf: ' + str(i) + '\33[0m')

                  i += 1
                  e = ec.EnergyCell(net_name=net_name[15],
                                    scenario=scenario_i,
                                    control_parameter=control_parameter,
                                    data_parameter=data_parameter,
                                    time_scope=time_scope_i,
                                    save_full_data=False,  # default: False
                                    verbose=False,  # default: False
                                    grid_analysis=False,  # default: True
                                    state_system_sizing=True) # default: False

                  e.run_pf_timeseries(grid_analysis=False)
                  # ------------
                  e.initiate_evaluation()

                  e.eva.calculate_relevant_outputdata(grid_analysis=grid_analysis)
                  if grid_analysis == True:
                      e.eva.calculate_net_problems()
                  # -------------

  finish = time.perf_counter()

  print(f'Finished in {round(finish-start, 2)} s')

###############################

#######################################################
### Run Multiple Simulation in multiprocessing mode ###
def run_mp_on_ec(time_scope_i, net_name_i, scenario_i, control_parameter):
        e = ec.EnergyCell(net_name = net_name[net_name_i],
                          scenario = scenario_i,
                          control_parameter = control_parameter,
                          data_parameter=data_parameter,
                          time_scope = time_scope_i,
                          save_full_data = False,
                          grid_analysis=True)
        e.run_pf_timeseries()

def run_multiple_simulations_multiprocessing(scenarios):
    start = time.perf_counter()

    pool = mp.Pool(6)
    time_scope = [time_scope_winter, time_scope_autumn, time_scope_spring, time_scope_summer]
    net_names = [7, 8, 9, 10, 11]

    with concurrent.futures.ProcessPoolExecutor() as executor:
      results = [executor.submit(run_mp_on_ec, time_scope_i, net_name_i, scenario_i, control_parameter) for scenario_i in scenarios for time_scope_i in time_scope for net_name_i in net_names]

    finish = time.perf_counter()

    print(f'Finished in {round(finish-start, 2)} s')

#######################################################


####################################
### Run Conversion csv -> pickle ###
def run_output_data_conversion(scenarios):

  evaluation_all = EvaAllCases.EvaluationAllCases(
                                 net_names = [7, 8, 9, 10, 11],
                                 scenarios = scenarios,#[[4,1,0,1,1,1,0]],
                                 time_scopes = [time_scope_winter, time_scope_summer, time_scope_autumn, time_scope_spring])

  print('Done')
####################################

#####################
### Run Economics ###
def run_economics(scenarios):
    for scenario_i in scenarios:
      for net_name_i in [7, 8, 9, 10, 11]:
        #print(' ')
        print('\33[32m' + 'Durchlauf: ' + str(scenario_i) + ' ' + str(net_name[net_name_i]) + '\33[0m')
        e_eco = Economics.MainEconomics(scenario_i, net_name[net_name_i], time_scope_all_seasons)
        e_eco.calculate_relevant_outputdata()
        e_eco.energyflow()

        ### determine annuity of investmentcosts (01)
        e_eco.determine_annuity_investments(include_grid_reinforce = False)

        ### determine operational expanses (02)
        e_eco.determine_operational_expanses()

        ### determine Costs and Revenues of Energyflows (03)
        e_eco.determine_local_energy_trading_price()
        e_eco.determine_grid_charges(include_grid_reinforce = False)
        e_eco.determine_energy_costs_revenues()

        # concate (01) - (03) in one table
        e_eco.write_to_conclusion_table()

        #e_eco.plot_costs_revenues_per_HH()



  # [4,1,0,1,1,1,0] Basis mit Abregelung							-
  # [4,1,0,1,1,0,1] Basis mit Netzausbau							-			
  # [8,1,3,3,3,1,0] Heimspeicher + flexible verbraucher				-
  # [8,1,5,3,3,1,0] Communityspeicher + flexible verbraucher		-
  # [8,1,3,3,3,1,1] moderater Netzausbau							Netzausbau implementieren / alles muss durchlaufen

#####################

#######################
scenarios = [
        #[1,0,0,0,0,0,0],
        #[2,0,0,1,1,0,0],
        #[2,0,0,1,1,1,0],
        #[3,1,0,0,0,0,0],
        #[3,1,0,0,0,1,0],
        #[4,1,0,1,1,0,1],
        #[4,1,0,1,1,0,0],
        #[4,1,0,1,1,1,0],
        #[6,1,1,1,1,0,0],
        #[6,1,1,1,1,1,0],
        #[6,1,2,1,1,0,0],
        #[6,1,2,1,1,1,0],
        #[6,1,3,1,1,0,0],
        #[6,1,3,1,1,1,0],
        #[6,1,4,1,1,0,0],
        #[6,1,4,1,1,1,0],
        #[6,1,5,1,1,0,0],
        ##[6,1,5,1,1,1,0],
        #[7,1,0,3,3,0,0],
        #[7,1,0,5,2,1,0],
        #[7,1,0,2,2,1,0],
        #[7,1,0,3,3,1,0],
        #[8,1,1,5,2,1,0], # evtl. nochmal simulieren, weil sachen überschieben wurden
        #[8,1,2,2,2,1,0], # evtl. nochmal simulieren, weil sachen überschieben wurden
        #[8,1,3,3,3,0,0],
        #[8,1,3,3,3,1,0],
        #[8,1,3,3,3,1,1],
        #[8,1,4,3,3,1,0],
        #[8,1,4,3,3,1,1],
        #[9,1,3,3,3,1,0],
        #[9,1,3,3,3,1,1],
                      ]
scenarios = [
    [8,2,0,2,2,0,0],
    [8,2,1,2,2,0,0],
    [8,2,2,2,2,0,0],
]

e, res_dict_energy, res_dict_net_problems=run_single_simulation()
#e, res_dict_energy, res_dict_net_problems=run_multiple_simulations(scenarios)
#run_multiple_simulations_no_grid(scenarios) # ToDo: Kann weg?
run_multiple_simulations_sizing_analysis(scenarios, system_sizes)
#run_multiple_simulations_multiprocessing(scenarios)
#run_output_data_conversion(scenarios)
#run_economics(scenarios)
#######################
