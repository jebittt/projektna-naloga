#pragma once
#include "Mreza.h"
#include <vector>
void zapisiVTK(const std::filesystem::path& pot,const Mreza& m,
               const std::vector<double>& GS,const std::vector<double>& J);

