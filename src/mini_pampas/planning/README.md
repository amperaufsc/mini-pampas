#  Path Planning Algorithms for Autonomous Racing
## 1. Introduction
Documentation for path planning, analyzing potential algorithms to develop code that receives coordinates from the Perception system of the 3D-printed cones that delimit the track, determines the midpoints between these cones, and handles situations where cones are missing.

## 2. Integration With Other Systems
The Planning system receives the coordinates of the cones detected by the Perception system.

Using these coordinates, it determines a path through the track by calculating suitable midpoints between the cones, including situations where some cones are missing.

The planned path is then sent to the Control system, which is responsible for controlling the car's movement along the trajectory.

<<<<<<< Updated upstream

## 3. Comparison Between Algorithms

### 3.2 Delaunay Triangulation
=======
 ## 3. Delaunay Triangulation
>>>>>>> Stashed changes

**Faces:** Triangular regions formed by edges.

**Edges:** Line segments connecting vertices.

**Convex:** A set is convex if the line segment
connecting any two points in the set lies
entirely within the set.

**Vertices:** Points where edges meet.



                   
```                 
     ^
    / \
   /   \
  /     \       
 /       \           
 ---------   
```      
A triangulation of a set of points is formed by connecting the points so that all faces are triangles and the outer edges form the convex hull of the points.

Delaunay triangulation is a special type of triangulation that connects points to form triangles in such a way that no point lies inside the circumcircle of any triangle.
#### Strengths
<<<<<<< Updated upstream
This method tends to produce better-shaped triangles by maximizing the minimum angle and avoiding long, skinny triangles when possible. However, it can still produce skinny triangles in some cases.
#### Weaknesses
It is harder to implement, requires more complex calculations, and may still produce skinny triangles, especially near the outer boundary.
#### Application to Autonomous Driving
In an autonomous racing car, the detected cones can be represented as points.

=======
This method tends to produce better-shaped triangles by maximizing the minimum angle and avoiding long, skinny triangles when possible. 
#### Weaknesses
It is harder to implement, requires more complex calculations, and may still produce skinny triangles, especially near the outer boundary.
#### Application to mini-pampas
In the track , Delauney the detected cones can be represented as points.
>>>>>>> Stashed changes
Delaunay triangulation can connect these points to form triangles. The algorithm can then be combined with other methods to identify connections between cones on opposite sides of the track.

The midpoints of suitable cone pairs can be used to generate a path through the track.
#### Code Example — Midpoint Calculation

The following MATLAB code demonstrates how to extract edges
from an existing triangulation, filter selected edges,
and calculate their midpoints.

```matlab
xPo = TO.Points(:,1);
yPo = TO.Points(:,2);

E = edges(TO); % triangulation edges

iseven = rem(E, 2) == 0; % neglect boundary edges
Eeven = E(any(iseven,2),:);

isodd = rem(Eeven,2) ~= 0;
Eodd = Eeven(any(isodd,2),:);

xmp = ((xPo(Eodd(:,1)) + xPo(Eodd(:,2)))/2);
ymp = ((yPo(Eodd(:,1)) + yPo(Eodd(:,2)))/2);

Pmp = [xmp ymp]; % midpoint coordinates
```
**Note:** This example assumes that the Delaunay triangulation has already been created and stored in the variable `TO`.

The edge filtering depends on the ordering of the cone vertices in the original example.

The calculated midpoints must also be ordered and validated
before generating a continuous trajectory.


<<<<<<< Updated upstream

### 3.4 Algorithm 


## 4. Conclusion
After analyzing the three algorithms, it is possible to conclude that both Dijkstra and A* find the lowest-cost paths between vertices in a graph. Therefore, both algorithms require a previously constructed graph.

On the other hand, Delaunay triangulation organizes the received points geometrically and connects them to form triangles using their coordinates.
## 5. Proposed Approach

Delaunay triangulation is proposed as the most suitable initial approach because it does not require a previously constructed graph and can organize the coordinates received from the Perception system geometrically.

The resulting connections can be used to identify suitable cone pairs and calculate their midpoints, helping to generate a path through the track.

When cones are missing, additional geometric rules may be necessary to estimate a valid path using the remaining detected cones.

Possible criteria to investigate include cone spacing,
track continuity, and the removal of invalid connections.

### 5.1 Initial Implementation Plan
=======
## 4. Conclusion
Although several complex geometric algorithms can be used for path planning, Delaunay Triangulation is the most widely adopted approach due to its inherent understanding of spatial proximity without requiring manual parameter tuning.

Other common algorithms fail to generalize across different track geometries:

Distance-Based Clustering (Fixed Radius): Connects every point within a predefined radius, which often generates excessive, redundant connections in narrow sections or leaves gaps in wider tracks.

Nearest Neighbor: Always connects a point to its closest adjacent neighbor, frequently linking cones along the same track boundary rather than bridging the left and right sides of the track.

By contrast, the geometric properties of a triangle make it ideal for spatial mapping: it is the smallest indivisible geometric primitive capable of tessellating a 2D planar surface while establishing a direct relationship between distance, direction, and free navigable area. By maximizing the minimum internal angles, Delaunay triangulation naturally connects opposite boundaries across the empty track space.

Note: While the Mini-Pampas is an autonomous test platform rather than a high-speed race car, this triangulation pipeline is scale-invariant and designed to transfer directly to full-scale autonomous racing architectures.

## 5.1 Initial Implementation Plan 
>>>>>>> Stashed changes

The initial implementation will use fictitious cone coordinates to simulate data received from the Perception system.

1. Create coordinate sets representing cones on both sides of the track.
2. Calculate the midpoints between corresponding cone pairs.
3. Visualize the calculated midpoints and the resulting path.
4. Apply Delaunay triangulation to investigate possible connections between cones.
5. Test how missing cones affect the calculated path.

The initial tests will be performed in Python. Integration with ROS 2 will be investigated after the basic calculations have been tested.

## 6. References

- [Delaunay Triangulation](https://ianthehenry.com/posts/delaunay/)
<<<<<<< Updated upstream
- [Wiley — Research Article](https://onlinelibrary.wiley.com/doi/10.1155/2021/8881684)
- [NetworkX — Documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.weighted.dijkstra_path.html)
=======
>>>>>>> Stashed changes
- [MathWorks — Formula Student Driverless](https://blogs.mathworks.com/student-lounge/2022/10/03/path-planning-for-formula-student-driverless-cars-using-delaunay-triangulation/)
