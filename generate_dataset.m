% Influencer Budget Co-pilot: generate synthetic datasets in MATLAB.
% Save this script in the influencer_copilot project root, then click Run.
% No extra MATLAB toolboxes are needed. Existing CSVs will be overwritten.
clear; clc;
rng(42, 'twister');

%% 1. Configure the dataset
N = 100;
postsPerInfluencer = 8;
platforms = {'Instagram'; 'YouTube'; 'TikTok'};
categories = {'Skincare'; 'Beauty'; 'Lifestyle'; 'Fashion'; ...
              'Fitness'; 'Technology'; 'Food'};
platformCDF = cumsum([0.55 0.35 0.10]);
categoryCDF = cumsum([0.24 0.21 0.19 0.13 0.10 0.07 0.06]);
platformCDF(end) = 1;
categoryCDF(end) = 1;
viewFactor = [1.00; 0.90; 1.25];
paidViewFactor = [0.85; 0.78; 1.05];

%% 2. Generate 100 influencer profiles
influencer_id = arrayfun(@(i) sprintf('INF%03d', i), (1:N)', 'UniformOutput', false);
influencer_name = arrayfun(@(i) sprintf('Creator %03d', i), (1:N)', 'UniformOutput', false);
platformIndex = zeros(N, 1);
categoryIndex = zeros(N, 1);
for i = 1:N
    platformIndex(i) = find(rand() <= platformCDF, 1, 'first');
    categoryIndex(i) = find(rand() <= categoryCDF, 1, 'first');
end
platform = platforms(platformIndex);
category = categories(categoryIndex);
% Log-uniform follower counts include both small and large creators.
followers = floor(exp(log(5000) + rand(N,1) .* log(1500000/5000)));
% Engagement rate is a percentage, e.g. 5.4 means 5.4 percent.
engagement_rate = round(min(12, max(0.8, ...
    7 - 1.2 .* log10(followers./5000) + 1.1 .* randn(N,1))), 2);
average_views = floor(followers .* (0.12 + 0.53 .* rand(N,1)) ...
    .* viewFactor(platformIndex));
% Promotion cost is INR per paid post, rounded to the nearest Rs. 500.
promotion_cost = max(1500, 500 .* round((1500 + 0.045 .* followers ...
    + 0.065 .* average_views) .* (0.7 + 0.7 .* rand(N,1)) ./ 500));

influencers = table(influencer_id, influencer_name, platform, followers, ...
    engagement_rate, average_views, category, promotion_cost);

%% 3. Generate 800 historical campaign records for ML training
% Eight simulated paid posts per influencer, with pre-campaign feature snapshots.
idx = repelem((1:N)', postsPerInfluencer);
M = numel(idx);
history = influencers(idx, :);
history.followers = floor(history.followers .* (0.65 + 0.35 .* rand(M,1)));
history.average_views = floor(history.average_views .* (0.65 + 0.50 .* rand(M,1)));
history.engagement_rate = round(min(15, max(0.5, ...
    history.engagement_rate + 0.5 .* randn(M,1))), 2);
history.promotion_cost = max(500, 500 .* round(history.promotion_cost ...
    .* (0.8 + 0.3 .* rand(M,1)) ./ 500));
postNumber = repmat((1:postsPerInfluencer)', N, 1);
history.campaign_id = arrayfun(@(i,j) sprintf('INF%03d-%d', i,j), ...
    idx, postNumber, 'UniformOutput', false);
% Outcomes are simulated with random multiplicative noise, not measured data.
history.actual_views = max(1, floor(history.average_views ...
    .* paidViewFactor(platformIndex(idx)) .* exp(0.27 .* randn(M,1))));
history.actual_engagements = max(0, floor(history.actual_views ...
    .* history.engagement_rate ./ 100 .* exp(-0.1 + 0.24 .* randn(M,1))));

%% 4. Validate and export both CSVs
assert(height(influencers) == N);
assert(height(history) == N * postsPerInfluencer);
assert(numel(unique(influencers.influencer_id)) == N);
assert(numel(unique(history.campaign_id)) == M);
assert(all(influencers.promotion_cost > 0));
assert(all(history.actual_views >= 1 & history.actual_engagements >= 0));

root = fileparts(mfilename('fullpath'));
if isempty(root)
    root = pwd;
end
outputDir = fullfile(root, 'data');
if ~exist(outputDir, 'dir')
    mkdir(outputDir);
end
writetable(influencers, fullfile(outputDir, 'influencers.csv'));
writetable(history, fullfile(outputDir, 'historical_campaigns.csv'));

%% 5. Display a preview and the output location
fprintf('Created %d fictional influencer profiles.\n', height(influencers));
fprintf('Created %d simulated historical campaign records.\n', height(history));
fprintf('CSV files saved in: %s\n', outputDir);
disp(influencers(1:5,:));
disp(history(1:5,:));
