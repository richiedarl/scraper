# A small example run that reduces limits for quick demo.
import json
cfg = json.load(open('config.json'))
cfg['twitter']['max_results_per_keyword'] = 10
cfg['instagram']['max_posts'] = 5
cfg['tiktok']['max_posts'] = 5
open('config.sample.json','w').write(json.dumps(cfg, indent=4))
print('Sample config written to config.sample.json. Run python main.py to execute a full run.')
