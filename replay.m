% Regenerate the 994 plotted samples of Figure 4 ("Calibration of a propagation model") of Correa,
% Barcelo, Morell & Lopez Vicario, Sensors 17(8):1927 (2017), https://doi.org/10.3390/s17081927,
% from MATLAB's default random stream. Runs in MATLAB and in GNU Octave.
%
% rng('default'); rand(2039,1);                        % 2039 draws are consumed first
% d = 20*rand(1000,1); rss = -56 - 25*log10(d) + sqrt(10)*randn(1000,1);
% A sample is plotted only if -100 <= rss <= -30. The published values are the dots read from the
% article PDF (extract_figure_points.py), compared within 0.001 pt of page length.
%
% In MATLAB, rand and randn are MATLAB's own. Octave's randn is a different algorithm, so there the
% same Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a position line) feeds
% rand directly (bit-identical to MATLAB's) and zig_randn_from_state.m, which rebuilds MATLAB's
% ziggurat transform and starts at the word after the last rand draw.

skip = 2039; n = 1000;
if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
  rand(skip, 1);
  d = 20 * rand(n, 1);
  z = zig_randn_from_state(n, 'mt19937_seed5489_state.txt', 2 * (skip + n));
else
  rng('default');
  rand(skip, 1);
  d = 20 * rand(n, 1);
  z = randn(n, 1);
end
rss = -56 - 25 * log10(d) + sqrt(10) * z;
k = find(rss >= -100 & rss <= -30);

P = dlmread('Sensors-2017-PMC5580254-10.3390--s17081927-rss-calibration-plotted-dots.csv', ',', 1, 0);
% columns: sample, draw_order, x_pt, y_pt, Distance (m), RSS (dBm)
if size(P, 1) ~= numel(k)
  error('number of plotted dots (%d) differs from generated samples inside the axes (%d)', size(P, 1), numel(k));
end
tol_x = 0.001 * 20 / 200.7;     % 0.001 pt in metres  (the x axis spans 200.7 pt for 20 m)
tol_y = 0.001 * 70 / 158.4;     % 0.001 pt in dBm     (the y axis spans 158.4 pt for 70 dBm)
okx = abs(P(:, 5) - d(k)) <= tol_x;
oky = abs(P(:, 6) - rss(k)) <= tol_y;
printf('samples above -30 dBm (not plotted): %s\n', mat2str(skip + find(rss > -30)' - 1));
printf('%d of %d plotted values reproduced in MATLAB/Octave (%d of %d distances, %d of %d RSS values)\n', ...
       sum(okx) + sum(oky), 2 * numel(k), sum(okx), numel(k), sum(oky), numel(k));
